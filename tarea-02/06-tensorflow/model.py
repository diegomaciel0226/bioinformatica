"""Clasifica una imagen con MobileNetV2 preentrenado en ImageNet."""
from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit("Uso: python model.py <ruta_imagen>")
image_path = Path(sys.argv[1])
if not image_path.is_file():
    raise SystemExit(f"Imagen inexistente: {image_path}")

import numpy as np
import tensorflow as tf

print("TensorFlow:", tf.__version__)
print("Cargando MobileNetV2 (ImageNet)...")
model = tf.keras.applications.MobileNetV2(weights="imagenet")
print("Cargando imagen:", image_path)
image = tf.keras.utils.load_img(image_path, target_size=(224, 224))
array = np.expand_dims(tf.keras.utils.img_to_array(image), axis=0)
array = tf.keras.applications.mobilenet_v2.preprocess_input(array)
predictions = model(array, training=False).numpy()
print("Predicciones (top 3):")
for _, label, probability in tf.keras.applications.mobilenet_v2.decode_predictions(predictions, top=3)[0]:
    print(f"{label}: {probability * 100:.2f}%")
