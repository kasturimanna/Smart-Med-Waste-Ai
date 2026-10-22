import os, json
from ai_model import classifier

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

images_to_test = [
    ("Urine Bag (User Upload)", os.path.join(BASE_DIR, "uploads/835cbdb8b1.png")),
    ("Urine Bag (Validation)", os.path.join(BASE_DIR, "test_validation_images/urine_bag.png")),
    ("White Gauze (User Upload)", os.path.join(BASE_DIR, "uploads/9466c56017.png")),
    ("Cotton Gauze (Validation)", os.path.join(BASE_DIR, "test_validation_images/cotton_gauze.jpg")),
    ("Clean Paper", os.path.join(BASE_DIR, "test_validation_images/clean_paper.png")),
    ("Plastic Test Tube", os.path.join(BASE_DIR, "test_validation_images/plastic_test_tube.jpg")),
    ("Glass Test Tube", os.path.join(BASE_DIR, "test_validation_images/glass_test_tube.jpg")),
    ("Syringe with Needle", os.path.join(BASE_DIR, "test_validation_images/syringe_with_needle.jpg")),
    ("Needle Only", os.path.join(BASE_DIR, "test_validation_images/needle_only.jpg")),
    ("Broken Glass Vial", os.path.join(BASE_DIR, "test_validation_images/broken_glass_vial.jpg")),
    ("Expired Medicine", os.path.join(BASE_DIR, "test_validation_images/expired_medicine.jpg")),
    ("Non-Medical Mouse", os.path.join(BASE_DIR, "test_validation_images/non_medical_mouse.jpg"))
]

print(f"{'Item':<26} | {'Predicted Object':<35} | {'Conf':<6} | {'Bin':<18} | {'Req Conf?':<10} | {'Status'}")
print("-" * 125)

for label, path in images_to_test:
    if not os.path.exists(path):
        print(f"{label:<26} | MISSING FILE: {path}")
        continue
    with open(path, "rb") as f:
        img_bytes = f.read()
    filename = os.path.basename(path)
    res = classifier.classify_image(img_bytes, filename=filename)
    obj = res.get("object_detected", "N/A")
    conf = f"{res.get('confidence', 0.0):.1f}%"
    bin_name = res.get("recommended_bin", "N/A")
    req_conf = str(res.get("requires_confirmation", False))
    stat = res.get("status_label", "N/A")
    print(f"{label:<26} | {obj:<35} | {conf:<6} | {bin_name:<18} | {req_conf:<10} | {stat}")
