FROM python:3.11-slim

WORKDIR /app

# Install dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 -r requirements.txt

# Copy source
COPY . .

# Default: run the FastAPI service
# Override with: docker run ... streamlit run app.py --server.port 8501
CMD ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000"]
