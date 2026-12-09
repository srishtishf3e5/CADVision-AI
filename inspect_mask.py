import json
from pathlib import Path

import numpy as np
from PIL import Image
import cv2

ROOT = Path(__file__).resolve().parents[1]

CASES = [
    {
        "name": "case1",
        "folder": ROOT / "dataset",
        "cad": "FG_00.png",
        "mask": "Mask_00_00.bmp",
        "json": "0000.json",
    },
    {
        "name": "case2",
        "folder": ROOT / "dataset" / "TestCase2",
        "cad": "FG_00.png",
        "mask": "Mask_00_00.bmp",
        "json": "0000.json",
    },
]

OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)

for case in CASES:
    folder = case["folder"]

    cad = Image.open(folder / case["cad"]).convert("RGBA")
    cad_array = np.array(cad)

    # Composite transparent CAD pixels onto black
    rgb = cad_array[:, :, :3]
    alpha = cad_array[:, :, 3:4] / 255.0
    base = (rgb * alpha).astype(np.uint8)

    # Red channel contains the stencil labels
    mask = np.array(
        Image.open(folder / case["mask"]).convert("RGB")
    )[:, :, 0]

    with open(folder / case["json"], "r") as f:
        mapping = json.load(f)

    components = next(iter(mapping.values()))

    if base.shape[:2] != mask.shape:
        raise ValueError(f"Image and mask dimensions differ in {case['name']}")

    overlay = base.copy()
    rng = np.random.default_rng(42)

    print(f"\n--- {case['name'].upper()} ---")

    for component in components:
        stencil = int(component["StencilValue"])
        name = component["Name"]

        region = mask == stencil
        count = int(np.count_nonzero(region))

        if count == 0:
            print(f"{stencil:2} | {name} | NOT IN MASK")
            continue

        color = rng.integers(60, 256, size=3, dtype=np.uint8)
        overlay[region] = (
            0.45 * overlay[region] + 0.55 * color
        ).astype(np.uint8)

        print(f"{stencil:2} | {name} | {count:,} pixels")

    # Highlight component boundaries
    edges = cv2.Canny(mask, 0, 1)
    overlay[edges > 0] = [255, 255, 255]

    output_path = OUTPUT / f"{case['name']}_mask_overlay.jpg"
    Image.fromarray(overlay).save(output_path, quality=95)

    print("Saved:", output_path)

print("\nVisualization completed!")
