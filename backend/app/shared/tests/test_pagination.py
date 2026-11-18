"""Test phân trang chuẩn (`app.shared.pagination`, docs/spec.md §8.2)."""

import pytest
from pydantic import ValidationError

from app.shared.pagination import MAX_PAGE_LIMIT, Page, PageParams


def test_skip_is_computed_from_page_and_limit() -> None:
    assert PageParams(page=1, limit=20).skip == 0
    assert PageParams(page=3, limit=20).skip == 40


def test_limit_above_max_is_rejected() -> None:
    with pytest.raises(ValidationError):
        PageParams(page=1, limit=MAX_PAGE_LIMIT + 1)


def test_page_must_be_positive() -> None:
    with pytest.raises(ValidationError):
        PageParams(page=0, limit=10)


def test_build_page_keeps_total() -> None:
    params = PageParams(page=2, limit=2)
    page = Page[int].build([3, 4], params, total=5)
    assert page.items == [3, 4]
    assert (page.page, page.limit, page.total) == (2, 2, 5)
