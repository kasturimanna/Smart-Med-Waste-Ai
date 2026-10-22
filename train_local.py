"""
SmartMedWaste AI — Local Training Pipeline (Medical Waste 4.0)
Trains a transfer-learning MobileNetV3-Large model directly on your PC.
No internet uploads required. Reads directly from the local dataset folder.
"""

import os
import sys
import json
import time
import copy
from PIL import Image
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset", "Medical Waste 4.0")
OUTPUT_WEIGHTS = os.path.join(BASE_DIR, "SmartMedWasteAI", "medical_waste_mobilenetv3.pth")
OUTPUT_MAPPING = os.path.join(BASE_DIR, "SmartMedWasteAI", "class_mapping.json")

NUM_THREADS = max(1, os.cpu_count() - 1 if os.cpu_count() else 4)
torch.set_num_threads(NUM_THREADS)
print(f"[Local Trainer] Hardware: CPU (Optimized with {NUM_THREADS} threads)")

CPCB_STATUTORY_REGISTRY = {
    "gauze": {
        "label": "Blood-Soiled Cotton, Gauze & Dressings",
        "cpcb_bin": "Yellow Bin",
        "category": "Yellow - Soiled & Infectious Waste",
        "container_type": "Non-chlorinated yellow plastic biohazard bag",
        "treatment": "Incineration in high-temperature dual-chamber incinerator or Plasma Pyrolysis"
    },
    "glove_pair_latex": {
        "label": "Contaminated Latex Examination Gloves (Pair)",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "glove_pair_nitrile": {
        "label": "Contaminated Nitrile Examination Gloves (Pair)",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "glove_pair_surgery": {
        "label": "Contaminated Surgical Sterile Gloves (Pair)",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "glove_single_latex": {
        "label": "Contaminated Single Latex Glove",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "glove_single_nitrile": {
        "label": "Contaminated Single Nitrile Glove",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "glove_single_surgery": {
        "label": "Contaminated Single Surgical Glove",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Autoclaving followed by shredding and registered polymer recycling"
    },
    "medical_cap": {
        "label": "Disposable Non-Woven Medical Bouffant Cap",
        "cpcb_bin": "Yellow Bin",
        "category": "Yellow - Soiled & Infectious Waste",
        "container_type": "Non-chlorinated yellow plastic biohazard bag",
        "treatment": "Incineration in high-temperature dual-chamber incinerator"
    },
    "medical_glasses": {
        "label": "Medical Protective Safety Glasses / Visor",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red container",
        "treatment": "Chemical disinfection (1-2% Sodium Hypochlorite) followed by plastic recycling"
    },
    "shoe_cover_pair": {
        "label": "Disposable Medical Shoe Covers (Pair)",
        "cpcb_bin": "Yellow Bin",
        "category": "Yellow - Soiled & Infectious Waste",
        "container_type": "Non-chlorinated yellow plastic biohazard bag",
        "treatment": "Incineration in high-temperature dual-chamber incinerator"
    },
    "shoe_cover_single": {
        "label": "Disposable Medical Shoe Cover (Single)",
        "cpcb_bin": "Yellow Bin",
        "category": "Yellow - Soiled & Infectious Waste",
        "container_type": "Non-chlorinated yellow plastic biohazard bag",
        "treatment": "Incineration in high-temperature dual-chamber incinerator"
    },
    "test_tube": {
        "label": "Laboratory Specimen Test Tube (Plastic/Glass)",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated red autoclavable container (or Blue box if glass)",
        "treatment": "Autoclaving or Microwave disinfection followed by recycling"
    },
    "urine_bag": {
        "label": "Urine Drainage Bag & Tubing Set",
        "cpcb_bin": "Red Bin",
        "category": "Red - Contaminated Recyclable Waste",
        "container_type": "Non-chlorinated autoclavable red plastic bag",
        "treatment": "Drain contents into sluice sink, followed by Autoclaving & Polymer recycling"
    }
}

class LocalMedicalWasteDataset(Dataset):
    def __init__(self, samples, transform=None):
        self.samples = samples
        self.transform = transform

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, label = self.samples[idx]
        with Image.open(path) as img:
            img = img.convert("RGB")
            if self.transform:
                img = self.transform(img)
        return img, label

def main():
    print(f"[Local Trainer] Scanning dataset from: {DATASET_DIR}")
    if not os.path.exists(DATASET_DIR):
        print(f"Error: Dataset directory not found at {DATASET_DIR}")
        return

    classes = sorted([d for d in os.listdir(DATASET_DIR) if os.path.isdir(os.path.join(DATASET_DIR, d))])
    class_to_idx = {c: i for i, c in enumerate(classes)}
    
    samples = []
    for c in classes:
        p = os.path.join(DATASET_DIR, c)
        for f in os.listdir(p):
            if not f.endswith("_l.png") and not f.endswith("_r.png") and f.lower().endswith((".jpg", ".jpeg", ".png")):
                samples.append((os.path.join(p, f), class_to_idx[c]))

    print(f"[Local Trainer] Loaded {len(samples)} high-resolution RGB images across {len(classes)} classes.")

    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(10),
        transforms.ColorJitter(brightness=0.15, contrast=0.15),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    torch.manual_seed(42)
    n_total = len(samples)
    n_train = int(0.85 * n_total)
    n_val = n_total - n_train
    
    indices = torch.randperm(n_total).tolist()
    train_samples = [samples[i] for i in indices[:n_train]]
    val_samples = [samples[i] for i in indices[n_train:]]

    train_dataset = LocalMedicalWasteDataset(train_samples, transform=train_transform)
    val_dataset = LocalMedicalWasteDataset(val_samples, transform=val_transform)

    batch_size = 32
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    print(f"[Local Trainer] Train Split: {len(train_samples)} | Validation Split: {len(val_samples)}")
    print("[Local Trainer] Loading pretrained MobileNetV3-Large backbone...")
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT)

    for param in model.features[:-2].parameters():
        param.requires_grad = False

    in_features = model.classifier[0].in_features
    model.classifier = nn.Sequential(
        nn.Linear(in_features, 256),
        nn.Hardswish(),
        nn.Dropout(p=0.25),
        nn.Linear(256, len(classes))
    )

    device = torch.device("cpu")
    model = model.to(device)

    EPOCHS = 10
    criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
    optimizer = optim.AdamW(filter(lambda p: p.requires_grad, model.parameters()), lr=1e-3, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=EPOCHS, eta_min=1e-5)

    best_val_acc = 0.0
    best_weights = copy.deepcopy(model.state_dict())

    print(f"\n[Local Trainer] Starting local training ({EPOCHS} Epochs on CPU)...")
    start_time = time.time()

    for epoch in range(EPOCHS):
        t0 = time.time()
        model.train()
        running_loss = 0.0
        running_corrects = 0

        for inputs, labels in train_loader:
            optimizer.zero_grad()
            outputs = model(inputs)
            loss = criterion(outputs, labels)
            _, preds = torch.max(outputs, 1)
            loss.backward()
            optimizer.step()

            running_loss += loss.item() * inputs.size(0)
            running_corrects += torch.sum(preds == labels.data).item()

        scheduler.step()
        train_loss = running_loss / len(train_samples)
        train_acc = (running_corrects / len(train_samples)) * 100.0

        model.eval()
        val_loss = 0.0
        val_corrects = 0

        with torch.no_grad():
            for inputs, labels in val_loader:
                outputs = model(inputs)
                loss = criterion(outputs, labels)
                _, preds = torch.max(outputs, 1)
                val_loss += loss.item() * inputs.size(0)
                val_corrects += torch.sum(preds == labels.data).item()

        val_loss = val_loss / len(val_samples)
        val_acc = (val_corrects / len(val_samples)) * 100.0
        epoch_sec = time.time() - t0

        is_best = ""
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_weights = copy.deepcopy(model.state_dict())
            is_best = "⭐ (Best Checkpoint Saved)"

        print(f"Epoch [{epoch+1:02d}/{EPOCHS:02d}] ({epoch_sec:.1f}s) "
              f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.1f}% || "
              f"Val Loss: {val_loss:.4f} | Val Acc: {val_acc:.1f}% {is_best}")

    total_time = time.time() - start_time
    print(f"\n[Local Trainer] Training finished in {total_time // 60:.0f}m {total_time % 60:.0f}s!")
    print(f"[Local Trainer] 🏆 Best Validation Accuracy: {best_val_acc:.2f}%")

    os.makedirs(os.path.dirname(OUTPUT_WEIGHTS), exist_ok=True)
    torch.save({
        "state_dict": best_weights,
        "classes": classes,
        "val_acc": best_val_acc,
        "architecture": "mobilenet_v3_large"
    }, OUTPUT_WEIGHTS)
    print(f"[Local Trainer] Saved model weights to: {OUTPUT_WEIGHTS}")

    metadata = {
        "dataset": "Medical Waste 4.0",
        "classes": classes,
        "best_val_acc": float(f"{best_val_acc:.2f}"),
        "statutory_mapping": CPCB_STATUTORY_REGISTRY
    }
    with open(OUTPUT_MAPPING, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"[Local Trainer] Saved CPCB statutory mapping to: {OUTPUT_MAPPING}")
    print("[Local Trainer] Integration complete! SmartMedWaste AI is ready to use the trained model.")

if __name__ == "__main__":
    main()
