"""Nghiệp vụ báo cáo: tổng hợp check-in theo khoảng ngày và phân bổ task (docs/spec.md §8, §10).

Giới hạn để không quét vô hạn (đồng thời được ghi ở `rules.py`):
  - khoảng ngày tối đa 31 ngày; ngày tương lai không được tính;
  - tối đa 2000 nhân viên (trần của `EmployeeRepository`) và 20.000 cặp nhân viên x ngày mỗi request;
  - danh sách người chưa xác nhận/trễ cắt ở 200 dòng (số khớp thật nằm ở `items_total`);
  - tối đa 10.000 task mỗi lần tổng hợp.
Vượt giới hạn thì trả 422 kèm gợi ý thu hẹp bộ lọc, không cắt âm thầm làm sai số liệu.

Phân quyền: HR/ADMIN toàn công ty; MANAGER chỉ nhân viên trực tiếp, không gồm chính mình, ở báo cáo check-in (`team_employee_ids`);
phạm vi task vẫn "mình + nhóm" (`visible_employee_ids`) nhưng cột theo người phụ trách bỏ quản lý. Lọc theo
người/phòng ban/quản lý ngoài phạm vi được AND vào bộ lọc nên cho kết quả rỗng, không lộ dữ liệu (TC14).
"""

from typing import Any

from bson import ObjectId

from app.core.errors import validation_error
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import MAX_SCAN, EmployeeRepository
from app.features.employees.scope import team_employee_ids, visible_employee_ids
from app.features.reports.aggregation import count_overdue, count_tasks, group_tasks, select_rows, summarize_days
from app.features.reports.mappers import UNASSIGNED_DEPARTMENT_LABEL, to_checkin_row, to_day_status, to_group_rows
from app.features.reports.queries import build_report_employee_query, build_task_report_query
from app.features.reports.repository import MAX_TASKS_SCAN, ReportRepository
from app.features.reports.rules import (
    MAX_PROBLEM_ROWS,
    days_to_scan,
    ensure_workload_within_limit,
    resolve_range,
)
from app.features.reports.schemas import (
    CheckinSummaryOut,
    CheckinSummaryQuery,
    TaskCounts,
    TaskSummaryOut,
    TaskSummaryQuery,
)
from app.shared.object_id import to_object_id


class ReportService:
    """Nghiệp vụ báo cáo; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(self, reports: ReportRepository, employees: EmployeeRepository, resolver: StatusResolver) -> None:
        self._reports = reports
        self._employees = employees
        self._resolver = resolver

    async def checkin_summary(self, actor: AuthUser, filters: CheckinSummaryQuery) -> CheckinSummaryOut:
        """Tổng hợp check-in của nhân viên đang làm việc trong phạm vi quyền, theo khoảng ngày.

        Trạng thái từng (nhân viên, ngày) được suy ra bằng `StatusResolver` vì người chưa xác nhận/được miễn trừ không có
        document trong DB (docs/spec.md §7.4, TC18).
        """
        now = utcnow()
        today = await self._resolver.default_business_date(now)
        start, end = resolve_range(filters.from_date, filters.to_date, today)
        days = days_to_scan(start, end, today)

        employees = await self._load_employees(actor, filters)
        ensure_workload_within_limit(len(employees), len(days))

        schedules = await self._resolver.schedules_for(employees) if employees else {}
        statuses = []
        for day in days:
            resolved = await self._resolver.resolve_many(employees, day, now, schedules)
            statuses.extend(to_day_status(item) for item in resolved.values())

        summary, per_day = summarize_days(statuses)
        rows, total = select_rows(statuses, filters.status, MAX_PROBLEM_ROWS)
        department_ids = {row.employee["department_id"] for row in rows if row.employee.get("department_id")}
        names = await self._reports.department_names(department_ids)
        return CheckinSummaryOut(
            from_date=start.isoformat(),
            to_date=min(end, today).isoformat(),
            active_employees=len(employees),
            summary=summary,
            overdue_not_checked_in=count_overdue(statuses),
            days=per_day,
            items=[to_checkin_row(row, names) for row in rows],
            items_total=total,
            items_truncated=total > len(rows),
        )

    async def task_summary(self, actor: AuthUser, filters: TaskSummaryQuery) -> TaskSummaryOut:
        """Phân bổ task theo trạng thái, số quá hạn, theo phòng ban và theo người phụ trách."""
        today_iso = (await self._resolver.default_business_date(utcnow())).isoformat()
        visible = await visible_employee_ids(actor, self._employees)
        assignee_id = to_object_id(filters.assignee_id)
        query = build_task_report_query(
            visible_employee_ids=visible,
            assignee_id=assignee_id,
            department_id=to_object_id(filters.department_id),
            status=filters.status.value if filters.status else None,
            due_from=filters.due_from,
            due_to=filters.due_to,
        )
        if query is None:
            return TaskSummaryOut(
                business_date=today_iso, totals=TaskCounts(), by_department=[], by_assignee=[]
            )

        tasks = await self._reports.find_tasks(query, MAX_TASKS_SCAN + 1)
        if len(tasks) > MAX_TASKS_SCAN:
            raise validation_error(
                "Có quá nhiều công việc để tổng hợp. Hãy lọc theo phòng ban, người phụ trách hoặc khoảng ngày hạn.",
                {"max_tasks": MAX_TASKS_SCAN},
            )

        # Cột "theo người phụ trách" chỉ liệt kê người trong nhóm (MANAGER: nhân viên trực tiếp, không gồm chính mình):
        # task có người ngoài nhóm không làm lộ người đó. Tổng và cột theo phòng ban vẫn tính task của chính quản lý
        # vì phạm vi task là "mình + nhóm" (spec §8.2); chỉ dòng tên quản lý bị bỏ khỏi cột này.
        listed_assignees = _listed_assignees(await team_employee_ids(actor, self._employees), assignee_id)
        by_department = group_tasks(tasks, lambda task: [task.get("department_id")], today_iso)
        by_assignee = group_tasks(
            tasks,
            lambda task: [
                person
                for person in task.get("assignee_ids", [])
                if listed_assignees is None or person in listed_assignees
            ],
            today_iso,
        )
        department_names = await self._reports.department_names(key for key in by_department if key is not None)
        people = await self._employees.get_many(key for key in by_assignee if key is not None)
        return TaskSummaryOut(
            business_date=today_iso,
            totals=count_tasks(tasks, today_iso),
            by_department=to_group_rows(by_department, department_names, missing_key_label=UNASSIGNED_DEPARTMENT_LABEL),
            by_assignee=to_group_rows(
                by_assignee, {doc["_id"]: doc["full_name"] for doc in people}, missing_key_label="(không rõ)"
            ),
        )

    # --- Hàm phụ ---

    async def _load_employees(self, actor: AuthUser, filters: CheckinSummaryQuery) -> list[dict[str, Any]]:
        """Nhân viên đang làm việc trong phạm vi quyền + bộ lọc; vượt trần số nhân viên thì báo lỗi thay vì cắt âm thầm."""
        query = build_report_employee_query(
            # Chỉ nhân viên trực tiếp (không gồm quản lý) để khớp danh sách "Cần chú ý" và Nhóm hôm nay.
            visible_employee_ids=await team_employee_ids(actor, self._employees),
            department_id=to_object_id(filters.department_id),
            manager_id=to_object_id(filters.manager_id),
            employee_id=to_object_id(filters.employee_id),
        )
        if query is None:
            return []
        employees = await self._employees.find_many(query, MAX_SCAN + 1)
        if len(employees) > MAX_SCAN:
            raise validation_error("Có quá nhiều nhân viên trong phạm vi. Hãy lọc theo phòng ban hoặc quản lý.")
        return employees


def _listed_assignees(visible: list[ObjectId] | None, assignee_id: ObjectId | None) -> set[ObjectId] | None:
    """Tập người được liệt kê ở cột "theo người phụ trách"; None là không giới hạn (HR/ADMIN không lọc người)."""
    if assignee_id is not None:
        return {assignee_id}
    return None if visible is None else set(visible)
