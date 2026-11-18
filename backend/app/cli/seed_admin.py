"""Tạo tài khoản ADMIN đầu tiên (docs/spec.md §13.2). Chạy: `python -m app.cli.seed_admin`.

Idempotent: nếu email ADMIN đã tồn tại thì không làm gì. Email/mật khẩu lấy từ biến môi trường
`SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD`; tài khoản buộc đổi mật khẩu ở lần đăng nhập đầu.
"""

import asyncio
import logging
import sys

from pymongo.errors import DuplicateKeyError

from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.password_policy import find_password_problem
from app.core.roles import Role
from app.core.security import hash_password
from app.core.time import utcnow
from app.db.client import create_client
from app.db.indexes import ensure_indexes
from app.features.employees.factory import new_employee_document
from app.features.employees.repository import EmployeeRepository

logger = logging.getLogger(__name__)

ADMIN_EMPLOYEE_CODE = "ADMIN001"


async def seed_admin() -> int:
    """Tạo ADMIN nếu chưa có. Trả mã thoát tiến trình: 0 thành công/đã tồn tại, 1 cấu hình sai."""
    settings = get_settings()
    email = (settings.seed_admin_email or "").strip().lower()
    password = settings.seed_admin_password or ""
    if not email or not password:
        logger.error("Thiếu SEED_ADMIN_EMAIL hoặc SEED_ADMIN_PASSWORD trong môi trường.")
        return 1
    problem = find_password_problem(password)
    if problem is not None:
        logger.error("SEED_ADMIN_PASSWORD không đạt chính sách: %s", problem)
        return 1

    client = create_client(settings)
    try:
        db = client[settings.mongodb_db]
        await ensure_indexes(db)
        employees = EmployeeRepository(db)

        if await employees.get_by_email(email) is not None:
            logger.info("Tài khoản %s đã tồn tại, bỏ qua.", email)
            return 0

        document = new_employee_document(
            employee_code=ADMIN_EMPLOYEE_CODE,
            full_name=settings.seed_admin_name,
            email=email,
            password_hash=await asyncio.to_thread(hash_password, password),
            role=Role.ADMIN,
            now=utcnow(),
        )
        try:
            await employees.insert(document)
        except DuplicateKeyError:
            logger.error("Mã nhân viên %s đã được dùng bởi tài khoản khác.", ADMIN_EMPLOYEE_CODE)
            return 1
        logger.info("Đã tạo ADMIN %s (buộc đổi mật khẩu ở lần đăng nhập đầu).", email)
        return 0
    finally:
        await client.close()


def main() -> None:
    configure_logging()
    sys.exit(asyncio.run(seed_admin()))


if __name__ == "__main__":
    main()
