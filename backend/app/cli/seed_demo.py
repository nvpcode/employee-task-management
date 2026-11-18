"""Nạp DỮ LIỆU THỬ để xem giao diện (chỉ dùng khi phát triển, KHÔNG chạy trên môi trường thật).

Chạy:
  python -m app.cli.seed_demo            # tạo tài khoản + task thử (idempotent)
  python -m app.cli.seed_demo --clean    # xóa sạch dữ liệu thử đã tạo

Mọi bản ghi thử có mã nhân viên bắt đầu bằng `DEMO` nên `--clean` chỉ xóa đúng chúng, không đụng tài khoản thật (kể cả ADMIN).
Mật khẩu tài khoản thử được sinh ngẫu nhiên và in ra MỘT lần lúc tạo (hoặc đặt bằng biến môi trường `DEMO_PASSWORD`);
không ghi vào file nào trong repo. Tài khoản thử không buộc đổi mật khẩu để đăng nhập xem ngay.
"""

import argparse
import asyncio
import logging
import os
import secrets
import sys
import uuid
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from app.core.business_time import to_business_date
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.password_policy import find_password_problem
from app.core.roles import Role
from app.core.security import hash_password
from app.core.time import utcnow
from app.db import collections
from app.db.client import create_client
from app.db.indexes import ensure_indexes
from app.features.employees.factory import new_employee_document
from app.features.employees.repository import EmployeeRepository

logger = logging.getLogger(__name__)

DEMO_CODE_PREFIX = "DEMO"
DEMO_EMAIL_DOMAIN = "demo.example.com"

# (mã, họ tên, email, vai trò, tên quản lý trực tiếp theo mã hoặc None)
_DEMO_PEOPLE = [
    ("DEMO001", "Trần Minh Quản Lý", f"manager@{DEMO_EMAIL_DOMAIN}", Role.MANAGER, None),
    ("DEMO002", "Nguyễn Thị Lan", f"lan@{DEMO_EMAIL_DOMAIN}", Role.EMPLOYEE, "DEMO001"),
    ("DEMO003", "Lê Văn Hùng", f"hung@{DEMO_EMAIL_DOMAIN}", Role.EMPLOYEE, "DEMO001"),
    ("DEMO004", "Phạm Thu Hà", f"ha@{DEMO_EMAIL_DOMAIN}", Role.EMPLOYEE, "DEMO001"),
]


def _checklist(*items: tuple[str, bool]) -> list[dict[str, Any]]:
    return [{"id": uuid.uuid4().hex[:12], "title": title, "done": done} for title, done in items]


def _build_tasks(today_iso_offset: Callable[[int], str], owners: dict[str, ObjectId]) -> list[dict[str, Any]]:
    """Task thử bao phủ các tình huống của màn "Hôm nay": ưu tiên, quá hạn, checklist, chưa tới ngày bắt đầu, đã xong."""
    lan, hung, manager = owners["DEMO002"], owners["DEMO003"], owners["DEMO001"]

    def task(title: str, assignee: ObjectId, **fields: Any) -> dict[str, Any]:
        now = utcnow()
        return {
            "title": title,
            "description": None,
            "creator_id": manager,
            "assignee_ids": [assignee],
            "department_id": None,
            "priority": "medium",
            "status": "todo",
            "start_date": None,
            "due_date": None,
            "labels": [],
            "checklist_items": [],
            "created_at": now,
            "updated_at": now,
            **fields,
        }

    return [
        # --- Lan: ngày làm việc đầy đủ, dùng để thử giao diện ---
        task(
            "Soạn báo cáo tuần",
            lan,
            priority="high",
            status="in_progress",
            due_date=today_iso_offset(0),
            checklist_items=_checklist(
                ("Tổng hợp số liệu bán hàng", True),
                ("Viết nhận xét", False),
                ("Gửi quản lý duyệt", False),
                ("Lưu bản PDF", False),
            ),
        ),
        task("Trả lời email khách hàng ABC", lan, due_date=today_iso_offset(1)),
        task("Cập nhật tài liệu hướng dẫn sử dụng", lan, priority="low"),
        task(
            "Đối soát công nợ tháng trước",
            lan,
            priority="urgent",
            status="blocked",
            due_date=today_iso_offset(-3),  # quá hạn
            checklist_items=_checklist(("Lấy sao kê ngân hàng", True), ("Đối chiếu hóa đơn", False), ("Báo kế toán trưởng", False)),
        ),
        task("Chuẩn bị họp sprint tuần sau", lan, start_date=today_iso_offset(5)),  # chưa tới ngày bắt đầu: không hiện hôm nay
        task("Gửi hợp đồng đã ký", lan, status="done", due_date=today_iso_offset(-1)),  # đã xong: không hiện
        # --- Hùng: ít việc, để thử trường hợp đơn giản ---
        task("Kiểm tra kho cuối tuần", hung, priority="high", due_date=today_iso_offset(0)),
        task("Nhập liệu đơn hàng mới", hung),
        # --- Quản lý: việc của chính họ ---
        task("Duyệt báo cáo tuần của nhóm", manager, due_date=today_iso_offset(1)),
    ]


async def _seed(db: AsyncDatabase, password: str) -> None:
    settings = get_settings()
    employees = EmployeeRepository(db)
    password_hash = await asyncio.to_thread(hash_password, password)
    now = utcnow()

    owners: dict[str, ObjectId] = {}
    created_any = False
    for code, name, email, role, manager_code in _DEMO_PEOPLE:
        existing = await employees.get_by_email(email)
        if existing is not None:
            owners[code] = existing["_id"]
            continue
        document = new_employee_document(
            employee_code=code,
            full_name=name,
            email=email,
            password_hash=password_hash,
            role=role,
            now=now,
            manager_id=owners.get(manager_code) if manager_code else None,
            position="Quản lý nhóm" if role == Role.MANAGER else "Nhân viên",
            must_change_password=False,
        )
        owners[code] = (await employees.insert(document))["_id"]
        created_any = True

    if not created_any:
        logger.info("Tài khoản thử đã tồn tại; giữ nguyên mật khẩu cũ và không tạo thêm task. Dùng --clean rồi chạy lại để làm mới.")
        return

    today = to_business_date(now, settings.app_timezone)

    def today_iso_offset(days: int) -> str:
        return (today + timedelta(days=days)).isoformat()

    tasks = _build_tasks(today_iso_offset, owners)
    await db[collections.TASKS].insert_many(tasks)
    logger.info("Đã tạo %s tài khoản thử và %s task.", len(owners), len(tasks))
    print("\nTài khoản thử (cùng một mật khẩu):")
    for _, name, email, role, _ in _DEMO_PEOPLE:
        print(f"  {role.value:<8} {email:<32} {name}")
    print(f"Mật khẩu: {password}\n(chỉ hiển thị một lần; không lưu vào file nào)")


async def _clean(db: AsyncDatabase) -> None:
    """Xóa nhân viên thử và mọi thứ gắn với họ: task, check-in, nghỉ phép."""
    demo_ids = [doc["_id"] async for doc in db[collections.EMPLOYEES].find({"employee_code": {"$regex": f"^{DEMO_CODE_PREFIX}"}}, {"_id": 1})]
    if not demo_ids:
        logger.info("Không có dữ liệu thử để xóa.")
        return
    tasks = await db[collections.TASKS].delete_many({"$or": [{"creator_id": {"$in": demo_ids}}, {"assignee_ids": {"$in": demo_ids}}]})
    checkins = await db[collections.DAILY_CHECKINS].delete_many({"employee_id": {"$in": demo_ids}})
    leaves = await db[collections.LEAVE_REQUESTS].delete_many({"employee_id": {"$in": demo_ids}})
    people = await db[collections.EMPLOYEES].delete_many({"_id": {"$in": demo_ids}})
    logger.info(
        "Đã xóa %s nhân viên, %s task, %s check-in, %s đơn nghỉ phép (đều là dữ liệu thử).",
        people.deleted_count,
        tasks.deleted_count,
        checkins.deleted_count,
        leaves.deleted_count,
    )


async def run(clean: bool) -> int:
    settings = get_settings()
    client = create_client(settings)
    try:
        db = client[settings.mongodb_db]
        if clean:
            await _clean(db)
            return 0
        await ensure_indexes(db)
        password = os.environ.get("DEMO_PASSWORD") or f"{secrets.token_urlsafe(9)}a1"
        problem = find_password_problem(password)
        if problem is not None:
            logger.error("DEMO_PASSWORD không đạt chính sách: %s", problem)
            return 1
        await _seed(db, password)
        return 0
    finally:
        await client.close()


def main() -> None:
    configure_logging()
    parser = argparse.ArgumentParser(description="Nạp hoặc xóa dữ liệu thử (chỉ dùng khi phát triển).")
    parser.add_argument("--clean", action="store_true", help="xóa dữ liệu thử đã tạo")
    sys.exit(asyncio.run(run(parser.parse_args().clean)))


if __name__ == "__main__":
    main()
