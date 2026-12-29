# Use an official Python runtime as the base image
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

# Install OS-level libraries required by OpenCV
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better Docker layer caching
COPY requirements.txt ./

# Install Python dependencies
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

#newly added line to manage progressbar behaviour
RUN pip uninstall -y progressbar && pip install --no-cache-dir progressbar2

# Install model dependencies
RUN python -c "import cv2, cvlib as cv, numpy as np; cv.detect_common_objects(np.zeros((416,416,3), dtype=np.uint8), model='yolov3-tiny', confidence=0.5)"
# RUN python -c "import cv2, cvlib as cv, numpy as np; img=np.zeros((416,416,3), dtype=np.uint8); cv.detect_common_objects(img, model='yolov3-tiny', confidence=0.5); cv.detect_common_objects(img, model='yolov3', confidence=0.5)"

# Copy the rest of the project
COPY . .

EXPOSE 8080

# Start the API so it listens on 0.0.0.0 and Cloud Run's PORT
CMD ["sh", "-c", "python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080}"]
