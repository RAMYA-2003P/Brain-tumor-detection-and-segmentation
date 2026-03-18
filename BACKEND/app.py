

# import os
# import uuid
# import base64
# import numpy as np
# import tensorflow as tf
# import mysql.connector
# from flask import Flask, request, jsonify
# from werkzeug.utils import secure_filename
# from PIL import Image
# from flask_cors import CORS
# from io import BytesIO

# # ---------------------------
# # Load Models
# # ---------------------------
# classification_model = tf.keras.models.load_model("newtensorflowmodelCNN.h5")
# segmentation_model = tf.keras.models.load_model("best_unetmodel.h5")

# # ---------------------------
# # Constants
# # ---------------------------
# IMG_SIZE = 224
# SEG_IMG_SIZE = 128
# CLASS_LABELS = ["Glioma", "Meningioma", "NoTumor", "Pituitary"]
# DEFAULT_PIXEL_SPACING = [0.5, 0.5]  # mm per pixel

# # ---------------------------
# # Flask App Setup
# # ---------------------------
# app = Flask(__name__)
# CORS(app)
# UPLOAD_FOLDER = "uploads"
# os.makedirs(UPLOAD_FOLDER, exist_ok=True)
# app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
# ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# # ---------------------------
# # MySQL Database Connection
# # ---------------------------
# db = mysql.connector.connect(
#     host="localhost",
#     user="root",
#     password="ramci@2003R",
#     database="tumor_db"
# )

# # ---------------------------
# # Helper Functions
# # ---------------------------
# def allowed_file(filename):
#     return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# def preprocess_for_classification(image_path):
#     image = Image.open(image_path).convert("RGB")
#     image = image.resize((IMG_SIZE, IMG_SIZE))
#     img_array = np.array(image) / 255.0
#     return np.expand_dims(img_array, axis=0)

# def preprocess_for_segmentation(image_path):
#     image = Image.open(image_path).convert("L")
#     image = image.resize((SEG_IMG_SIZE, SEG_IMG_SIZE))
#     img_array = np.array(image) / 255.0
#     img_array = np.expand_dims(img_array, axis=-1)
#     return np.expand_dims(img_array, axis=0)

# def mask_to_base64(mask):
#     mask = np.squeeze(mask)
#     mask = (mask * 255).astype(np.uint8)
#     pil_img = Image.fromarray(mask)
#     buffer = BytesIO()
#     pil_img.save(buffer, format="PNG")
#     return base64.b64encode(buffer.getvalue()).decode("utf-8")

# def calculate_tumor_area(mask, pixel_spacing):
#     binary_mask = (mask > 0.5).astype(np.uint8)
#     tumor_pixels = np.sum(binary_mask)
#     pixel_area_mm2 = pixel_spacing[0] * pixel_spacing[1]
#     tumor_area_mm2 = tumor_pixels * pixel_area_mm2
#     tumor_area_cm2 = tumor_area_mm2 / 100.0  # convert mm² to cm²
#     return round(tumor_area_cm2, 2)

# def get_tumor_info(tumor_name):
#     cursor = db.cursor(dictionary=True)
#     query = "SELECT description, info_url FROM tumors WHERE name = %s"
#     cursor.execute(query, (tumor_name,))
#     result = cursor.fetchone()
#     cursor.close()
#     return result or {"description": "No information available", "info_url": ""}

# # ---------------------------
# # Prediction Endpoint
# # ---------------------------
# @app.route("/predict", methods=["POST"])
# def predict():
#     if "image" not in request.files:
#         return jsonify({"error": "No image provided"}), 400

#     file = request.files["image"]
#     if file.filename == "" or not allowed_file(file.filename):
#         return jsonify({"error": "Invalid file type"}), 400

#     filename = secure_filename(file.filename)
#     file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
#     file.save(file_path)

#     # Preprocess image
#     class_image = preprocess_for_classification(file_path)
#     seg_image = preprocess_for_segmentation(file_path)

#     # Classification prediction
#     classification_pred = classification_model.predict(class_image)[0]
#     predicted_index = np.argmax(classification_pred)
#     classification_label = CLASS_LABELS[predicted_index]
#     confidence_score = float(classification_pred[predicted_index])

#     # Segmentation prediction
#     segmentation_mask = segmentation_model.predict(seg_image)[0]
#     segmentation_mask_base64 = mask_to_base64(segmentation_mask)

#     # Calculate tumor area (if tumor exists)
#     tumor_area_cm2 = None
#     if classification_label != "NoTumor":
#         tumor_area_cm2 = calculate_tumor_area(segmentation_mask, DEFAULT_PIXEL_SPACING)

#     # Tumor info from database
#     tumor_info = (
#         get_tumor_info(classification_label)
#         if classification_label != "NoTumor"
#         else {"description": "No tumor detected", "info_url": ""}
#     )

#     result = {
#         "prediction": classification_label,
#         "confidence": confidence_score if classification_label != "NoTumor" else None,
#         "segmentation_mask": segmentation_mask_base64,
#         "description": tumor_info["description"],
#         "info_url": tumor_info["info_url"],
#         "tumor_area_cm2": tumor_area_cm2,
#     }

#     return jsonify(result)

# # ---------------------------
# # Run the App
# # ---------------------------
# if __name__ == "__main__":
#     app.run(debug=True)







import os
import uuid
import base64
import numpy as np
import tensorflow as tf
import mysql.connector
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
from flask_cors import CORS
from io import BytesIO

# ---------------------------
# Load Models
# ---------------------------
classification_model = tf.keras.models.load_model("newtensorflowmodelCNN.h5")
segmentation_model = tf.keras.models.load_model("best_unetmodel.h5")

# ---------------------------
# Constants
# ---------------------------
IMG_SIZE = 224
SEG_IMG_SIZE = 128
CLASS_LABELS = ["Glioma", "Meningioma", "NoTumor", "Pituitary"]
DEFAULT_PIXEL_SPACING = [0.5, 0.5]  # mm per pixel

# ---------------------------
# Flask App Setup
# ---------------------------
app = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

# ---------------------------
# MySQL Database Connection
# ---------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="ramci@2003R",
    database="tumor_db"
)

# --------------------------
# Helper Functions
# --------------------------
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def preprocess_for_classification(image_path):
    image = Image.open(image_path).convert("RGB")
    image = image.resize((IMG_SIZE, IMG_SIZE))
    img_array = np.array(image) / 255.0
    return np.expand_dims(img_array, axis=0)

def preprocess_for_segmentation(image_path):
    image = Image.open(image_path).convert("L")
    image = image.resize((SEG_IMG_SIZE, SEG_IMG_SIZE))
    img_array = np.array(image) / 255.0
    img_array = np.expand_dims(img_array, axis=-1)
    return np.expand_dims(img_array, axis=0)

def mask_to_base64(mask):
    mask = np.squeeze(mask)
    mask = (mask * 255).astype(np.uint8)
    pil_img = Image.fromarray(mask)
    buffer = BytesIO()
    pil_img.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")

def calculate_tumor_area(mask, pixel_spacing):
    binary_mask = (mask > 0.5).astype(np.uint8)
    tumor_pixels = np.sum(binary_mask)
    pixel_area_mm2 = pixel_spacing[0] * pixel_spacing[1]
    tumor_area_mm2 = tumor_pixels * pixel_area_mm2
    tumor_area_cm2 = tumor_area_mm2 / 100.0  # convert mm² to cm²
    return round(tumor_area_cm2, 2)

def get_tumor_info(tumor_name):
    cursor = db.cursor(dictionary=True)
    query = "SELECT description, info_url FROM tumors WHERE name = %s"
    cursor.execute(query, (tumor_name,))
    result = cursor.fetchone()
    cursor.close()
    return result or {"description": "No information available", "info_url": ""}

# ---------------------------
# Prediction Endpoint
# ---------------------------
@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image provided"}), 400

    file = request.files["image"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Invalid file type"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    file.save(file_path)

    # Preprocess image
    class_image = preprocess_for_classification(file_path)
    seg_image = preprocess_for_segmentation(file_path)

    # Classification prediction
    classification_pred = classification_model.predict(class_image)[0]
    predicted_index = np.argmax(classification_pred)
    classification_label = CLASS_LABELS[predicted_index]
    confidence_score = float(classification_pred[predicted_index])

    # Segmentation prediction
    segmentation_mask = segmentation_model.predict(seg_image)[0]
    segmentation_mask_base64 = mask_to_base64(segmentation_mask)

    # Calculate tumor area (if tumor exists)
    tumor_area_cm2 = None
    if classification_label != "NoTumor":
        tumor_area_cm2 = calculate_tumor_area(segmentation_mask, DEFAULT_PIXEL_SPACING)

    # Tumor info from database
    tumor_info = (
        get_tumor_info(classification_label)
        if classification_label != "NoTumor"
        else {"description": "No tumor detected", "info_url": ""}
    )

    result = {
        "prediction": classification_label,
        "confidence": confidence_score if classification_label != "NoTumor" else None,
        "segmentation_mask": segmentation_mask_base64,
        "description": tumor_info["description"],
        "info_url": tumor_info["info_url"],
        "tumor_area_cm2": tumor_area_cm2,
    }

    return jsonify(result)

# ---------------------------
# Run the App
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True)
