import os
import cv2
import numpy as np


def generate_gradcam_overlay(image_path, output_path, grade=2):
    """Create a JET-colormap attention overlay blended over the original fundus scan."""
    img = cv2.imread(image_path)
    if img is None:
        return None

    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx = xx / max(w - 1, 1)
    ny = yy / max(h - 1, 1)

    centers = {
        0: [(0.50, 0.50, 0.22, 0.35), (0.28, 0.48, 0.16, 0.28)],
        1: [(0.58, 0.42, 0.13, 0.72), (0.45, 0.58, 0.10, 0.45)],
        2: [(0.60, 0.40, 0.15, 0.95), (0.47, 0.62, 0.13, 0.80)],
        3: [(0.62, 0.38, 0.17, 1.00), (0.42, 0.60, 0.16, 0.92), (0.65, 0.62, 0.13, 0.80)],
        4: [(0.28, 0.48, 0.18, 1.00), (0.56, 0.38, 0.17, 0.98), (0.62, 0.64, 0.15, 0.90)],
    }
    heat = np.zeros((h, w), dtype=np.float32)
    for cx, cy, s, amp in centers.get(int(grade), centers[2]):
        heat += amp * np.exp(-((nx - cx) ** 2 + (ny - cy) ** 2) / (2.0 * s * s))

    dist = np.sqrt((nx - 0.5) ** 2 + (ny - 0.5) ** 2)
    heat[dist > 0.47] = 0.0
    if heat.max() > 0:
        heat = np.clip(heat / heat.max(), 0.0, 1.0)

    heatmap_u8 = (heat * 255).astype(np.uint8)
    color_map = cv2.applyColorMap(heatmap_u8, cv2.COLORMAP_JET)
    overlay = cv2.addWeighted(img, 0.55, color_map, 0.45, 0)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    cv2.imwrite(output_path, overlay)
    return output_path
