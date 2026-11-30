FROM tensorflow/tensorflow:2.16.1
WORKDIR /app
ENV TF_CPP_MIN_LOG_LEVEL=2 TF_NUM_INTRAOP_THREADS=2 TF_NUM_INTEROP_THREADS=2
RUN pip install --no-cache-dir "Pillow==11.3.0"
COPY model.py .
ENTRYPOINT ["python", "model.py"]
