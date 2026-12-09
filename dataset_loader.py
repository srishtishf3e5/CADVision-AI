import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DATASET = ROOT / "dataset"

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg"}


def identify_file(filename):
    name = filename.lower()

    if "_real" in name:
        return "REAL"
    if "_cad" in name:
        return "CAD"
    if "_mask" in name:
        return "MASK"
    if name.endswith(".json"):
        return "JSON"

    return "OTHER"


def get_pair_key(filename):
    stem = Path(filename).stem.lower()

    for suffix in ["_real", "_cad", "_mask"]:
        stem = stem.replace(suffix, "")

    return stem


def inspect_dataset():
    print("\n" + "=" * 55)
    print("       CADVISION AI - DATASET INSPECTOR")
    print("=" * 55)

    if not DATASET.exists():
        print("Dataset folder not found!")
        return

    files = [p for p in DATASET.rglob("*") if p.is_file()]

    if not files:
        print("No files found in dataset folder.")
        return

    groups = {}

    for file in files:
        kind = identify_file(file.name)
        key = get_pair_key(file.name)

        if kind != "OTHER":
            groups.setdefault(key, {})[kind] = file

        print(f"\n[{kind}] {file.relative_to(DATASET)}")

        if file.suffix.lower() in IMAGE_EXTENSIONS:
            try:
                with Image.open(file) as img:
                    print("Dimensions:", img.size)
                    print("Image mode:", img.mode)
            except Exception as error:
                print("Image error:", error)

        elif file.suffix.lower() == ".json":
            try:
                data = json.loads(file.read_text())
                print("JSON type:", type(data).__name__)

                if isinstance(data, dict):
                    print("JSON keys:", list(data.keys())[:20])

                    for key, value in list(data.items())[:5]:
                        print(f"  {key}: {value}")

            except Exception as error:
                print("JSON error:", error)

    print("\n" + "=" * 55)
    print("DATASET SUMMARY")
    print("=" * 55)

    for key, group in sorted(groups.items()):
        print("\nPair:", key)

        for kind in ["REAL", "CAD", "MASK", "JSON"]:
            file = group.get(kind)
            status = str(file.relative_to(DATASET)) if file else "NOT FOUND"
            print(f"{kind:5}: {status}")

    print("\nDataset inspection completed!")


if __name__ == "__main__":
    inspect_dataset()
