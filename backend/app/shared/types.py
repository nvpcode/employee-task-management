"""Kiểu Pydantic dùng lại ở schema của nhiều feature."""

from typing import Annotated

from pydantic import AfterValidator, EmailStr, StringConstraints

# Chuỗi ObjectId hợp lệ (24 ký tự hex); sai định dạng bị từ chối ngay ở tầng schema (422).
ObjectIdStr = Annotated[str, StringConstraints(pattern=r"^[0-9a-fA-F]{24}$")]

# Email đã chuẩn hóa chữ thường để so khớp/unique nhất quán (`EmailStr` chỉ chuẩn hóa phần domain).
LowerEmail = Annotated[EmailStr, AfterValidator(str.lower)]
