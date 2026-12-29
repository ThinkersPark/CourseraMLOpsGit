
# Object detection models and utility functions for YOLOV3 model.

# cd "C:\Users\Oliwia Kozlowska\Python\MLOps"
# .\venv\Scripts\python.exe app\models.py


import os
import cv2

# Suppress TensorFlow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'

import cvlib as cv
from cvlib.object_detection import draw_bbox

from pathlib import Path

# def detect_and_draw_box(filename, model="yolov3-tiny", confidence=0.5):
def detect_and_draw_box(image_or_path, model="yolov3-tiny", confidence=0.5):
   
    """Detects common objects on an image and creates a new image with bounding boxes.
    Args:
        # filename (str): Filename of the image. Replaced with image_or_path(str or np.ndarray): 
        Image file path or numpy array representing the image. This allows the function
        to accept both file paths and numpy arrays.
        model (str): Either "yolov3" or "yolov3-tiny". Defaults to "yolov3-tiny".
        confidence (float, optional): Desired confidence level. Defaults to 0.5.
    
    Returns:
        tuple: (bbox, label, conf, output_image) - bounding boxes, labels, confidence scores, and output image
    """

    # Read the image into a numpy array
    # img = cv2.imread(filename)

    if isinstance(image_or_path, (str, Path)):
        img = cv2.imread(str(image_or_path))
    else:
        img = image_or_path
    
    if img is None:
        # raise FileNotFoundError(f"Image file not found: {filename}")
        raise FileNotFoundError(f"Image file not found: {image_or_path}")
    
    # Perform the object detection
    bbox, label, conf = cv.detect_common_objects(img, confidence=confidence, model=model)
    
    # Create a new image that includes the bounding boxes
    output_image = draw_bbox(img, bbox, label, conf)
    
    return bbox, label, conf, output_image
