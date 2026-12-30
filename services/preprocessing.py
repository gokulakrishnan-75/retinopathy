import numpy as np
from PIL import Image
from config import Config


def preprocess_image(image_path, target_size=(Config.IMAGE_WIDTH, Config.IMAGE_HEIGHT)):
    """Load, convert to RGB, resize to 224x224, and normalize to [0, 1] float32 batch tensor."""
    with Image.open(image_path) as img:
        img = img.convert('RGB').resize(target_size, Image.Resampling.LANCZOS)
        arr = np.asarray(img, dtype=np.float32) / 255.0
    return np.expand_dims(arr, axis=0)
