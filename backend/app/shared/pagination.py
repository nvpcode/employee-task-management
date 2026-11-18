"""Phân trang chuẩn cho mọi API danh sách (docs/spec.md §8.2): `page`, `limit` và response `{items, page, limit, total}`."""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")

MAX_PAGE_LIMIT = 100  # giới hạn số bản ghi mỗi trang để tránh quét cả collection


class PageParams(BaseModel):
    """Tham số phân trang lấy từ query string (`?page=1&limit=20`)."""

    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=MAX_PAGE_LIMIT)

    @property
    def skip(self) -> int:
        """Số bản ghi cần bỏ qua để tới đầu trang hiện tại."""
        return (self.page - 1) * self.limit


class Page(BaseModel, Generic[T]):
    """Phản hồi danh sách có phân trang."""

    items: list[T]
    page: int
    limit: int
    total: int  # tổng số bản ghi khớp bộ lọc (không chỉ trong trang này)

    @classmethod
    def build(cls, items: list[T], params: PageParams, total: int) -> "Page[T]":
        """Dựng phản hồi từ danh sách đã cắt trang và tổng số bản ghi."""
        return cls(items=items, page=params.page, limit=params.limit, total=total)
