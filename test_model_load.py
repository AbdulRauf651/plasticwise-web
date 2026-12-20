"""PlasticWise AI - local model check.

Usage (Command Prompt, inside the app folder, venv active):
    python test_model_load.py                      -> only checks that the model loads
    python test_model_load.py path\\to\\photo.jpg    -> also predicts that photo (top-3)
"""
import sys, json
from pathlib import Path

import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

HERE = Path(__file__).parent
MODEL_PATH = HERE / "models" / "plasticwise_mobilenetv2.keras"
NAMES_PATH = HERE / "models" / "class_names.json"
INFO_PATH = HERE / "models" / "model_info.json"
IMG_SIZE = 224

print("TensorFlow:", tf.__version__)

for p in (MODEL_PATH, NAMES_PATH):
    if not p.exists():
        sys.exit(f"File not found: {p}")

class_names = json.load(open(NAMES_PATH))
model = tf.keras.models.load_model(MODEL_PATH)
print("Model loaded OK.")
print("Input shape :", model.input_shape)
print("Output shape:", model.output_shape)
print("Classes     :", class_names)

if INFO_PATH.exists():
    print("model_info  :", json.load(open(INFO_PATH)))

if len(sys.argv) > 1:
    img_path = Path(sys.argv[1])
    if not img_path.exists():
        sys.exit(f"Image not found: {img_path}")
    # Same steps as in training: decode -> resize 224x224 -> MobileNetV2 preprocess
    img = tf.io.decode_image(tf.io.read_file(str(img_path)), channels=3, expand_animations=False)
    img = tf.image.resize(img, (IMG_SIZE, IMG_SIZE))
    img = tf.cast(tf.round(img), tf.uint8)
    x = preprocess_input(tf.cast(img, tf.float32))[None, ...]
    probs = model.predict(x, verbose=0)[0]
    top3 = np.argsort(-probs)[:3]
    print("\nTop-3 predictions for", img_path.name)
    for i in top3:
        print(f"  {class_names[i]:<12s} {probs[i] * 100:5.1f}%")
