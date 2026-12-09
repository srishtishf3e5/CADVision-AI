import cv2
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

images = [
    "dataset/BG_00.png",
    "dataset/BG_00_TestImage.png",
    "dataset/BG_00_TestImage2.png",
    "dataset/BG_00_TestImage3.png",
    "dataset/TestCase2/BG_00.png",
]

for filename in images:
    path = ROOT / filename
    if not path.exists():
        continue

    img = cv2.imread(str(path))
    h, w = img.shape[:2]

    scale = 1200 / w
    small = cv2.resize(img, (1200, int(h * scale)))

    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(
        clipLimit=2.0, tileGridSize=(8, 8)
    ).apply(gray)
    gray = cv2.GaussianBlur(gray, (9, 9), 1.5)

    print("\nIMAGE:", filename)
    print("Original dimensions:", w, "x", h)

    all_circles = []

    for threshold in [24, 30, 36]:
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=24,
            param1=100,
            param2=threshold,
            minRadius=7,
            maxRadius=60
        )

        found = [] if circles is None else circles[0]
        print(f"Threshold {threshold}: {len(found)} candidates")

        if threshold == 30:
            all_circles = found

    preview = small.copy()

    for x, y, r in all_circles:
        x, y, r = int(x), int(y), int(r)
        cv2.circle(preview, (x, y), r, (0, 255, 0), 2)
        cv2.circle(preview, (x, y), 2, (0, 0, 255), 3)

    output = OUT / (Path(filename).stem + "_fasteners.jpg")
    cv2.imwrite(str(output), preview)

    print("Selected candidates:", len(all_circles))
    print("Normalized positions (x, y):")

    for x, y, r in sorted(all_circles, key=lambda c: (c[1], c[0])):
        print(f"  ({x/1200:.3f}, {y/small.shape[0]:.3f}), radius={r:.1f}")

    print("Preview saved:", output)

print("\nDiagnostic completed.")
