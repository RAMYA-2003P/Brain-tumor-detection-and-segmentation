import os
import numpy as np
import cv2
from PIL import Image
import matplotlib.pyplot as plt
from skimage import morphology
from tensorflow.keras.models import load_model

# Load trained models
classification_model = load_model("newtensorflowmodelCNN.h5")
segmentation_model = load_model("brain_tumor_segmentation_unet.h5")

# Constants
CLASS_LABELS = ["Glioma", "Meningioma", "NoTumor", "Pituitary"]
IMG_SIZE = 224
SEGMENT_SIZE = (256, 256)
TEST_IMAGE_PATH = r"C:\Users\Ramya\Downloads\CNN\archive (2)\Testing\pituitary\Te-pi_0279.jpg"

# ✅ 1. Classification Preprocessing
def preprocess_for_classification(img_path):
    image = Image.open(img_path).convert("RGB")  # Convert to RGB
    image = image.resize((IMG_SIZE, IMG_SIZE))
    image_array = np.array(image) / 255.0  # Normalize pixel values
    return np.expand_dims(image_array, axis=0)

# ✅ 2. Segmentation Preprocessing (Grayscale + Enhancement)
def preprocess_for_segmentation(img_path):
    image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)  # Read as grayscale
    image = cv2.resize(image, SEGMENT_SIZE)

    # Apply CLAHE (Contrast Enhancement)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(image)

    # Normalize pixel values to 0-1
    image_array = enhanced.astype(np.float32) / 255.0
    return image_array.reshape(1, SEGMENT_SIZE[0], SEGMENT_SIZE[1], 1)

# ✅ 3. Load and Preprocess Dataset
def load_images_from_folders(base_image_dir, base_mask_dir, img_size=(256, 256)):
    images, masks = [], []

    for subfolder in ["0", "1", "2", "3"]:
        image_dir = os.path.join(base_image_dir, subfolder)
        mask_dir = os.path.join(base_mask_dir, subfolder)

        if not os.path.exists(image_dir) or not os.path.exists(mask_dir):
            print(f"⚠️ Warning: {subfolder} directory is missing. Skipping.")
            continue

        image_filenames = sorted(os.listdir(image_dir))
        mask_filenames = sorted(os.listdir(mask_dir))

        for img_name, mask_name in zip(image_filenames, mask_filenames):
            img_path = os.path.join(image_dir, img_name)
            mask_path = os.path.join(mask_dir, mask_name)

            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            mask = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE)

            if img is not None and mask is not None:
                img = cv2.resize(img, img_size) / 255.0
                mask = cv2.resize(mask, img_size) / 255.0

                images.append(img)
                masks.append(mask)

    return np.array(images).reshape(-1, img_size[0], img_size[1], 1), \
           np.array(masks).reshape(-1, img_size[0], img_size[1], 1)

# ✅ 4. Test Model Function
def test_models():
    print("🧪 Testing Classification...")
    cls_input = preprocess_for_classification(TEST_IMAGE_PATH)
    cls_pred = classification_model.predict(cls_input)
    cls_label = CLASS_LABELS[np.argmax(cls_pred)]
    cls_conf = float(np.max(cls_pred)) * 100
    print(f"✅ Predicted Tumor Type: {cls_label} ({cls_conf:.2f}%)")

    print("\n🧪 Testing Segmentation...")
    seg_input = preprocess_for_segmentation(TEST_IMAGE_PATH)
    seg_output = segmentation_model.predict(seg_input)[0, :, :, 0]

    # Threshold & clean mask
    binary_mask = (seg_output > 0.5).astype(np.uint8)

    # Remove small objects (artifacts)
    cleaned_mask = morphology.remove_small_objects(binary_mask.astype(bool), min_size=300)
    cleaned_mask = cleaned_mask.astype(np.uint8)

    print(f"✅ Tumor Region Pixels: {np.sum(cleaned_mask)}")

    # ✅ 5. Overlay the Mask on Original Image
    original = cv2.imread(TEST_IMAGE_PATH)
    original = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
    original_resized = cv2.resize(original, SEGMENT_SIZE)

    overlay = original_resized.copy()
    overlay[:, :, 0] = np.where(cleaned_mask == 1, 255, overlay[:, :, 0])  # Highlight tumor in red

    # ✅ 6. Visualization
    plt.figure(figsize=(15, 5))
    
    plt.subplot(1, 4, 1)
    plt.title("Original Image")
    plt.imshow(original_resized)
    plt.axis("off")

    plt.subplot(1, 4, 2)
    plt.title("Segmentation Output")
    plt.imshow(seg_output, cmap="gray")
    plt.axis("off")

    plt.subplot(1, 4, 3)
    plt.title("Tumor Mask (Cleaned)")
    plt.imshow(cleaned_mask, cmap="gray")
    plt.axis("off")

    plt.subplot(1, 4, 4)
    plt.title("Tumor Overlay")
    plt.imshow(overlay)
    plt.axis("off")

    plt.tight_layout()
    plt.show()

# ✅ 7. Run Testing
if __name__ == "__main__":
    test_models()
