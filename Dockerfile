# 네트워크 없이 빌드·실행되는 것이 규정 요건입니다 (실격 조건).
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY app/ /app/
CMD ["python3", "app.py"]
