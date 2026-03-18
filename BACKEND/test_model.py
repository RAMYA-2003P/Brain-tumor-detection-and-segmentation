from tensorflow.keras.models import load_model
import numpy as np

# Load the saved model
model = load_model("modelnew.h5")
print("Model loaded successfully!")
model.summary()

# Test with dummy input
input_data = np.random.random((1, 224, 224, 3))  # Dummy input with shape (batch_size, height, width, channels)
prediction = model.predict(input_data)
print("Prediction:", prediction)


