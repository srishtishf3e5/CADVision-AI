import cv2
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

CASES = [
    ("case1", ROOT / "dataset"),
    ("case2", ROOT / "dataset" / "TestCase2"),
]

for name, folder in CASES:
    print(f"\n--- {name.upper()} ---")

    real = cv2.imread(str(folder / "BG_00.png"))
    cad = cv2.imread(str(folder / "FG_00.png"))

    if real is None or cad is None:
        print("Could not load images.")
        continue

    real_gray = cv2.cvtColor(real, cv2.COLOR_BGR2GRAY)
    cad_gray = cv2.cvtColor(cad, cv2.COLOR_BGR2GRAY)

    # SIFT feature detection
    if hasattr(cv2, "SIFT_create"):
        detector = cv2.SIFT_create(nfeatures=5000)
        norm = cv2.NORM_L2
    else:
        detector = cv2.ORB_create(nfeatures=5000)
        norm = cv2.NORM_HAMMING

    kp_cad, des_cad = detector.detectAndCompute(cad_gray, None)
    kp_real, des_real = detector.detectAndCompute(real_gray, None)

    print("CAD features:", len(kp_cad))
    print("Real features:", len(kp_real))

    if des_cad is None or des_real is None:
        print("Insufficient features for alignment.")
        continue

    matcher = cv2.BFMatcher(norm)
    pairs = matcher.knnMatch(des_cad, des_real, k=2)

    good = [m for m, n in pairs if m.distance < 0.75 * n.distance]
    print("Good matches:", len(good))

    if len(good) < 8:
        print("Not enough matches for reliable homography.")
        continue

    src = np.float32(
        [kp_cad[m.queryIdx].pt for m in good]
    ).reshape(-1, 1, 2)

    dst = np.float32(
        [kp_real[m.trainIdx].pt for m in good]
    ).reshape(-1, 1, 2)

    H, inliers = cv2.findHomography(
        src, dst, cv2.RANSAC, 5.0
    )

    if H is None:
        print("Alignment failed.")
        continue

    count = int(inliers.sum())
    ratio = count / len(good)

    print("RANSAC inliers:", count)
    print("Inlier ratio:", round(ratio, 3))

    warped = cv2.warpPerspective(
        cad, H, (real.shape[1], real.shape[0])
    )

    overlay = cv2.addWeighted(real, 0.5, warped, 0.5, 0)

    path = OUT / f"{name}_registration.jpg"
    cv2.imwrite(str(path), overlay)
    print("Saved:", path)

    if ratio < 0.25:
        print("WARNING: Alignment may be unreliable.")
    else:
        print("Alignment candidate generated. Visual verification required.")

print("\nRegistration test completed.")
