import os
from collections import defaultdict

data_dir = r"c:\Users\kastu\Downloads\SmartMedWasteAI-website (1)\dataset\Medical Waste 4.0"
classes = [d for d in os.listdir(data_dir) if os.path.isdir(os.path.join(data_dir, d))]
stats = defaultdict(lambda: {"rgb": 0, "stereo_l": 0, "stereo_r": 0, "other": 0})

for c in sorted(classes):
    p = os.path.join(data_dir, c)
    for f in os.listdir(p):
        if f.endswith("_l.png"):
            stats[c]["stereo_l"] += 1
        elif f.endswith("_r.png"):
            stats[c]["stereo_r"] += 1
        elif f.lower().endswith((".jpg", ".jpeg", ".png")):
            stats[c]["rgb"] += 1
        else:
            stats[c]["other"] += 1

print(f"{'Class':<25} | {'RGB':<6} | {'Stereo L':<8} | {'Stereo R':<8} | {'Total':<6}")
print("-" * 65)
tot_rgb = 0
tot_all = 0
for c in sorted(classes):
    s = stats[c]
    tot = s["rgb"] + s["stereo_l"] + s["stereo_r"] + s["other"]
    tot_rgb += s["rgb"]
    tot_all += tot
    print(f"{c:<25} | {s['rgb']:>6} | {s['stereo_l']:>8} | {s['stereo_r']:>8} | {tot:>6}")
print("-" * 65)
print(f"Total RGB Images: {tot_rgb} | Total Images: {tot_all}")
