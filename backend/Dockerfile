FROM python:3.12-slim

# Không sinh .pyc và không đệm stdout để log hiện ngay trong `docker logs`.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

# Cài phụ thuộc trước để tận dụng cache layer khi chỉ sửa code.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Chạy bằng user thường, không dùng root.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

# `--proxy-headers`: tin X-Forwarded-* từ Nginx để lấy đúng IP client cho login_logs.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
