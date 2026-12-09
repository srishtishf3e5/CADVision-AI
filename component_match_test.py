import cv2, json, numpy as np

base = "dataset/"
cad = cv2.imread(base+"FG_00.png", 0)
real = cv2.imread(base+"BG_00.png", 0)
mask = cv2.imread(base+"Mask_00_00.bmp")[:,:,2]

scale = 0.35
size = (int(cad.shape[1]*scale), int(cad.shape[0]*scale))
cad = cv2.resize(cad, size)
real = cv2.resize(real, size)
mask = cv2.resize(mask, size, interpolation=cv2.INTER_NEAREST)

orb = cv2.ORB_create(nfeatures=5000)
kp_real, des_real = orb.detectAndCompute(real, None)

print("Component-wise feature matching:")
for value in sorted(np.unique(mask)):
    if value == 0:
        continue
    region = (mask == value).astype("uint8") * 255
    kp, des = orb.detectAndCompute(cad, region)
    if des is None or des_real is None:
        print(value, "NO FEATURES")
        continue
    matches = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(des, des_real, k=2)
    good = [m for pair in matches if len(pair)==2
            for m,n in [pair] if m.distance < 0.75*n.distance]
    print(value, "CAD features:", len(kp), "Real matches:", len(good))
