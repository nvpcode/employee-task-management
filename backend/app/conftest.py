"""Cấu hình dùng chung cho test: đặt biến môi trường tối thiểu trước khi `Settings` được khởi tạo."""

import os

# `Settings.jwt_secret` là bắt buộc (>= 32 ký tự); test không cần bí mật thật.
os.environ.setdefault("JWT_SECRET", "test-secret-test-secret-test-secret-123")
