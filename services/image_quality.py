import cv2
import numpy as np


def assess_image_quality(image_path):
    """Assess fundus photograph quality using OpenCV blur (Laplacian variance), brightness, and contrast."""
    img = cv2.imread(image_path)
    if img is None:
        return {'overall': 0, 'sharpness': 0, 'brightness': 0, 'contrast': 0, 'status': 'FAIL'}

    resized = cv2.resize(img, (224, 224))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    mask = gray > 10
    valid = gray[mask] if np.any(mask) else gray.ravel()

    mean_luma = float(np.mean(valid))
    std_contrast = float(np.std(valid))
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    sharpness = int(min(100, max(10, np.log10(lap_var + 1.0) * 38.0)))
    brightness = int(min(100, max(15, 100.0 - abs(mean_luma - 110.0) * 0.8)))
    contrast = int(min(100, max(15, (std_contrast / 58.0) * 100.0)))
    overall = int(round(sharpness * 0.45 + brightness * 0.25 + contrast * 0.30))

    if overall < 48:
        status = 'FAIL'
    elif overall < 72:
        status = 'WARN'
    else:
        status = 'PASS'

    return {
        'overall': overall,
        'sharpness': sharpness,
        'brightness': brightness,
        'contrast': contrast,
        'status': status,
        'raw': {
            'laplacian_var': round(lap_var, 2),
            'mean_brightness': round(mean_luma, 2),
            'contrast_std': round(std_contrast, 2)
        }
    }
