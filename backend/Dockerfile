FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATA_DIR=/data OMP_NUM_THREADS=2 TOKENIZERS_PARALLELISM=false PRELOAD=1 HF_HOME=/opt/models
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
RUN python -c 'from app.rag.embeddings import encoder; from app.rag.reranking import ranker; encoder(); ranker()' && useradd -m -u 10001 policy && mkdir -p /data && chown policy /data
ENV HF_HUB_OFFLINE=1
USER policy
EXPOSE 8000
CMD ["sh","-c","exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --no-access-log"]
