FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV MINGLE_MODE=demo
ENV MINGLE_ALLOW_CLOUD=1
ENV MINGLE_SEED_DEMO=1
ENV MINGLE_HOST=0.0.0.0
EXPOSE 8080
CMD ["python", "server.py"]
