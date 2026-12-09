import json
import csv
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset"
OUTPUT = ROOT / "outputs"
OUTPUT.mkdir(exist_ok=True)


def inspect_case(name, folder, real_file="BG_00.png"):
    print(f"\n{'=' * 55}")
    print(f"CADVISION AI | {name.upper()}")
    print("=" * 55)

    cad = np.array(Image.open(folder / "FG_00.png").convert("RGBA"))
    real_path = folder / real_file
    real = np.array(Image.open(real_path).convert("RGB"))
    mask = np.array(
        Image.open(folder / "Mask_00_00.bmp").convert("RGB")
    )[:, :, 0]

    with open(folder / "0000.json") as f:
        mapping = json.load(f)

    components = next(iter(mapping.values()))

    if cad.shape[:2] != mask.shape:
        raise ValueError("CAD and mask dimensions do not match")

    # Composite transparent CAD onto a dark background
    alpha = cad[:, :, 3:4] / 255.0
    cad_rgb = (cad[:, :, :3] * alpha).astype(np.uint8)

    rng = np.random.default_rng(42)
    overlay = cad_rgb.copy()
    rows = []

    print(f"Real image: {real.shape[1]} x {real.shape[0]}")
    print(f"CAD image:  {cad.shape[1]} x {cad.shape[0]}")
    print(f"Components in JSON: {len(components)}")

    for item in components:
        value = int(item["StencilValue"])
        component = item["Name"]
        region = mask == value
        pixels = int(region.sum())

        if pixels:
            color = rng.integers(70, 256, 3, dtype=np.uint8)
            overlay[region] = (
                0.45 * overlay[region] + 0.55 * color
            ).astype(np.uint8)

        rows.append({
            "component": component,
            "stencil_value": value,
            "cad_mask_pixels": pixels,
            "cad_reference": "VISIBLE" if pixels else "NOT IN MASK",
            "real_image_status": "UNVERIFIED",
            "confidence": "NOT AVAILABLE",
            "reason": "No reliable CAD-to-real alignment"
        })

        print(
            f"{value:2}. {component:45} "
            f"CAD pixels: {pixels:>9,} | "
            f"Physical status: UNVERIFIED"
        )

    # Save visual output
    edges = cv2.Canny(mask, 0, 1)
    overlay[edges > 0] = [255, 255, 255]

    Image.fromarray(overlay).save(
        OUTPUT / f"{name}_component_map.jpg", quality=95
    )

    # Save a copy of the real image for the dashboard
    Image.fromarray(real).save(
        OUTPUT / f"{name}_real_reference.jpg", quality=90
    )

    csv_path = OUTPUT / f"{name}_inspection.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print("\nComponents:", len(rows))
    print("Mask components present:", sum(r["cad_mask_pixels"] > 0 for r in rows))
    print("Physical status: UNVERIFIED pending visual evidence")
    print("Saved:", csv_path)

    return rows


if __name__ == "__main__":
    inspect_case("case1", DATASET)
    inspect_case("case2", DATASET / "TestCase2")
    print("\nCADVISION AI ENGINE COMPLETED")
