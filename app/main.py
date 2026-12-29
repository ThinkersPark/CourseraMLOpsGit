
# FastAPI server for object detection using YOLOV3 model.

import os
import io
from pathlib import Path
import cv2
import numpy as np
from enum import Enum
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse

try:
    from .models import detect_and_draw_box
except ImportError:
    from app.models import detect_and_draw_box

# Initialize FastAPI app
app = FastAPI(
    title='MLOps Object Detection API',
    description='Deploy YOLOV3 object detection model using FastAPI',
    version='1.0.0'
)

# Create directories for storing uploaded and processed images
os.makedirs('images_uploaded', exist_ok=True)
os.makedirs('images_with_boxes', exist_ok=True)


# Define available models using Enum
class Model(str, Enum):
    yolov3_tiny = "yolov3-tiny"
    yolov3 = "yolov3"


@app.get("/")
def home():
    """Root endpoint - API health check."""
    return {
        "message": "Congratulations! Your API is working as expected.",
        "docs": "Visit http://localhost:8000/docs for interactive documentation"
    }


@app.post("/predict")
def prediction(model: Model, file: UploadFile = File(...), confidence: float = 0.5):
    """
    Object detection endpoint.
    
    Args:
        model (Model): Which model to use (yolov3-tiny or yolov3)
        file (UploadFile): Image file to analyze
        confidence (float): Confidence threshold for detections (0.0-1.0)
    
    Returns:
        StreamingResponse: Image with bounding boxes drawn
    """
    
    # 1. VALIDATE INPUT FILE
    filename = file.filename
    if not filename:
        raise HTTPException(status_code=400, detail="No filename provided.")
    
    file_extension = filename.split(".")[-1].lower()
    if file_extension not in ("jpg", "jpeg", "png"):
        raise HTTPException(
            status_code=415, 
            detail="Unsupported file format. Please upload jpg, jpeg, or png."
        )
    
    # 2. TRANSFORM RAW IMAGE INTO CV2 IMAGE
    
    # Read image as a stream of bytes
    image_stream = io.BytesIO(file.file.read())
    
    # Start the stream from the beginning
    image_stream.seek(0)
    
    # Write the stream of bytes into a numpy array
    file_bytes = np.asarray(bytearray(image_stream.read()), dtype=np.uint8)
    
    # Decode the numpy array as an image
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    if image is None:
        raise HTTPException(status_code=400, detail="Could not decode image.")

    # Keep a copy of the original upload so the raw file is preserved
    original_image = image.copy()
    
    # 3. RUN OBJECT DETECTION MODEL
    
    try:
        bbox, label, conf, output_image = detect_and_draw_box(
            image, 
            model=model.value, 
            confidence=confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model inference failed: {str(e)}")
    
    # Save the original upload and the boxed output image
    upload_dir = Path("images_uploaded")
    boxed_dir = Path("images_with_boxes")
    upload_dir.mkdir(parents=True, exist_ok=True)
    boxed_dir.mkdir(parents=True, exist_ok=True)

    upload_path = upload_dir / filename
    boxed_path = boxed_dir / f"boxed_{filename}"

    cv2.imwrite(str(upload_path), original_image)
    cv2.imwrite(str(boxed_path), output_image)
    
    # 4. STREAM THE RESPONSE BACK TO THE CLIENT
    
    # Open the saved image for reading in binary mode
    file_image = open(boxed_path, mode="rb")
    
    # Return the image as a stream specifying media type
    return StreamingResponse(file_image, media_type="image/jpeg")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    import nest_asyncio

    # Allow async in notebook environments
    nest_asyncio.apply()

    # Local testing version (kept for reference)
    # uvicorn.run(
    #    app,
    #    host="127.0.0.1",
    #    port=8000,
    #    log_level="info"
    #)

    # Cloud-ready version 
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info"
    )

