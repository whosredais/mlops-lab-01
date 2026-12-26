FROM python:3.13-slim
LABEL org.opencontainers.image.title="MLOps Lab 5 - Churn API"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY . .
# A DVC checkout can reproduce the artifacts when they are absent.
RUN mkdir -p data models registry logs reports && \
    if [ ! -s registry/current_model.txt ]; then \
      python src/generate_data.py && python src/prepare_data.py && \
      python src/train.py --version v1 && python src/evaluate.py && \
      python src/register.py --gate-f1 0.60; \
    fi && \
    python -c "from src.api import load_model_if_needed; print('Active model:', load_model_if_needed()[0])"
EXPOSE 8000
CMD ["uvicorn", "src.api:app", "--host", "0.0.0.0", "--port", "8000"]
