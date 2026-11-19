"""Bản giả trong bộ nhớ của repository/audit để test luồng quên mật khẩu mà không cần MongoDB.

Các hàm giả mô phỏng đúng điều kiện truy vấn của bản thật (đặc biệt `consume`), nên test bắt được lỗi logic nghiệp vụ.
Lưu ý: giả lập chạy trong một event loop nên `consume` không có điểm chuyển ngữ cảnh giữa kiểm tra và đánh dấu — tính
nguyên tử THẬT chỉ được bảo đảm bởi `find_one_and_update` của MongoDB, test này chỉ kiểm tra service dùng đúng thao tác đó.
"""

from datetime import datetime
from typing import Any

from bson import ObjectId

from app.core.config import Settings
from app.core.security import hash_password

OLD_PASSWORD = "MatKhauCu12345"


def make_settings(**overrides: Any) -> Settings:
    return Settings(
        _env_file=None,
        jwt_secret="x" * 32,
        smtp_host="smtp.test",
        smtp_from="no-reply@test.example",
        frontend_base_url="https://hr.example.com",
        rate_limit_enabled=False,
        **overrides,
    )


def make_employee(
    email: str = "an@example.com", *, status: str = "active", locked: bool = False, must_change: bool = True
) -> dict[str, Any]:
    return {
        "_id": ObjectId(),
        "employee_code": "NV001",
        "full_name": "Nguyễn Văn An",
        "email": email,
        "status": status,
        "password_hash": hash_password(OLD_PASSWORD),
        "must_change_password": must_change,
        "token_version": 3,
        "failed_login_attempts": 5 if locked else 0,
        "locked_until": datetime(2099, 1, 1) if locked else None,
    }


class FakeEmployees:
    def __init__(self, *people: dict[str, Any]) -> None:
        self.people = {person["_id"]: person for person in people}

    async def get_by_email(self, email: str) -> dict[str, Any] | None:
        return next((p for p in self.people.values() if p["email"] == email), None)

    async def get_by_id(self, employee_id: ObjectId) -> dict[str, Any] | None:
        return self.people.get(employee_id)

    async def update_password(self, employee_id: ObjectId, password_hash: str, now: datetime) -> dict[str, Any] | None:
        person = self.people.get(employee_id)
        if person is None:
            return None
        person.update(password_hash=password_hash, must_change_password=False, updated_at=now)
        person["token_version"] += 1  # giống bản thật: thu hồi mọi phiên cũ
        return person

    async def reset_login_state(self, employee_id: ObjectId) -> None:
        self.people[employee_id].update(failed_login_attempts=0, locked_until=None)


class FakeResets:
    def __init__(self) -> None:
        self.docs: list[dict[str, Any]] = []

    async def insert(self, *, token_hash: str, employee_id: ObjectId, created_at: datetime, expires_at: datetime) -> None:
        self.docs.append(
            {
                "token_hash": token_hash,
                "employee_id": employee_id,
                "created_at": created_at,
                "expires_at": expires_at,
                "used_at": None,
            }
        )

    async def invalidate_pending(self, employee_id: ObjectId, now: datetime) -> None:
        for doc in self.docs:
            if doc["employee_id"] == employee_id and doc["used_at"] is None:
                doc["used_at"] = now

    async def find_usable(self, token_hash: str, now: datetime) -> dict[str, Any] | None:
        for doc in self.docs:
            if doc["token_hash"] == token_hash and doc["used_at"] is None and doc["expires_at"] > now:
                return doc
        return None

    async def consume(self, token_hash: str, now: datetime) -> dict[str, Any] | None:
        for doc in self.docs:
            if doc["token_hash"] == token_hash and doc["used_at"] is None and doc["expires_at"] > now:
                doc["used_at"] = now
                return doc
        return None


class FakeAudit:
    def __init__(self) -> None:
        self.records: list[dict[str, Any]] = []

    async def record(self, **kwargs: Any) -> None:
        self.records.append(kwargs)
