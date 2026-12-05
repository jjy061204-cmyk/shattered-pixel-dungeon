import numpy as np, sys
from PIL import Image
from scipy import ndimage as ndi
def render(C, COL):
    img = np.zeros((64, 64, 4), np.uint8)
    for y in range(64):
        for x in range(64):
            c = C[y][x]
            if c != '.': img[y, x, :3] = COL[c]; img[y, x, 3] = 255
    a = img[..., 3] > 0
    rg = ndi.binary_dilation(a, np.ones((3, 3))) & ~a
    img[rg] = (16, 10, 18, 255)
    return img
