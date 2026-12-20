"""PlasticWise AI - helper functions (model loading + prediction)."""
import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from PIL import Image, ImageOps
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

HERE = Path(__file__).parent
MODEL_PATH = HERE / "models" / "plasticwise_mobilenetv2.keras"
NAMES_PATH = HERE / "models" / "class_names.json"
GUIDE_PATH = HERE / "recycling_guide.json"
IMG_SIZE = 224


def load_assets():
    """Returns (model, class_names, guide). Raises FileNotFoundError if a file is missing."""
    for p in (MODEL_PATH, NAMES_PATH, GUIDE_PATH):
        if not p.exists():
            raise FileNotFoundError(f"Missing file: {p}")
    model = tf.keras.models.load_model(MODEL_PATH)
    class_names = json.load(open(NAMES_PATH))
    guide = json.load(open(GUIDE_PATH, encoding="utf-8"))
    return model, class_names, guide


def prepare_image(file_like):
    """Open an uploaded image and return it as an upright RGB PIL image."""
    img = Image.open(file_like)
    img = ImageOps.exif_transpose(img)   # fixes sideways phone photos
    return img.convert("RGB")


def predict(model, img):
    """Same steps as training: resize 224x224 -> round -> MobileNetV2 preprocess."""
    x = tf.image.resize(np.array(img), (IMG_SIZE, IMG_SIZE))
    x = tf.round(x)
    x = preprocess_input(tf.cast(x, tf.float32))[None, ...]
    return model.predict(x, verbose=0)[0]
