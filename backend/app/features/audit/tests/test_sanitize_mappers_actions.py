"""Test che trường nhạy cảm, mapper và danh mục nhãn hành động."""

from datetime import datetime, timezone

from bson import ObjectId

from app.features.audit.action_labels import ACTION_LABELS, declared_action_codes, list_action_options
from app.features.audit.mappers import to_audit_out, to_login_out
from app.features.audit.sanitize import REDACTED, redact

NOW = datetime(2026, 11, 18, 3, 0, tzinfo=timezone.utc)


def test_redact_hides_sensitive_keys_recursively() -> None:
    changes = {
        "password_hash": {"from": "abc", "to": "def"},
        "new_password": "x",
        "role": {"from": "HR", "to": "ADMIN"},
        "nested": {"SMTP_PASSWORD": "p", "ok": 1, "items": [{"api_token": "t", "name": "n"}]},
    }
    out = redact(changes)
    assert out["password_hash"] == REDACTED
    assert out["new_password"] == REDACTED
    assert out["role"] == {"from": "HR", "to": "ADMIN"}
    assert out["nested"]["SMTP_PASSWORD"] == REDACTED
    assert out["nested"]["ok"] == 1
    assert out["nested"]["items"] == [{"api_token": REDACTED, "name": "n"}]


def test_redact_does_not_mutate_input() -> None:
    original = {"token": "secret-value"}
    redact(original)
    assert original == {"token": "secret-value"}


def test_audit_mapper_resolves_names_label_and_redacts() -> None:
    actor = ObjectId()
    target = ObjectId()
    doc = {
        "_id": ObjectId(),
        "actor_id": str(actor),
        "action": "employee.update",
        "resource": "employee",
        "resource_id": str(target),
        "changes": {"role": {"from": "HR", "to": "ADMIN"}, "password_hash": {"to": "zzz"}},
        "created_at": NOW,
    }
    out = to_audit_out(doc, {str(actor): "Quản trị"}, {("employee", str(target)): "Lan"})
    assert out.actor_name == "Quản trị"
    assert out.resource_name == "Lan"
    assert out.action_label == ACTION_LABELS["employee.update"]
    assert out.changes["role"] == {"from": "HR", "to": "ADMIN"}
    assert out.changes["password_hash"] == REDACTED


def test_audit_mapper_handles_system_actor_and_unknown_action() -> None:
    doc = {
        "_id": ObjectId(),
        "actor_id": None,
        "action": "legacy.thing",
        "resource": "leave",
        "resource_id": None,
        "created_at": NOW,
    }
    out = to_audit_out(doc, {}, {})
    assert out.actor_name is None
    assert out.resource_name is None
    assert out.action_label == "legacy.thing"  # chưa có nhãn thì hiện mã
    assert out.changes == {}


def test_login_mapper() -> None:
    user_id = ObjectId()
    doc = {
        "_id": ObjectId(),
        "user_id": user_id,
        "email": "a@x.com",
        "success": False,
        "reason": "bad_password",
        "ip": "10.0.0.1",
        "user_agent": "UA",
        "logged_in_at": NOW,
    }
    out = to_login_out(doc, {str(user_id): "Lan"})
    assert (out.user_id, out.user_name, out.success, out.reason) == (str(user_id), "Lan", False, "bad_password")
    unknown = to_login_out({**doc, "user_id": None}, {})
    assert unknown.user_id is None and unknown.user_name is None


def test_every_declared_action_has_a_vietnamese_label() -> None:
    missing = [code for code in declared_action_codes() if code not in ACTION_LABELS]
    assert missing == [], f"Thiếu nhãn cho: {missing} (bổ sung vào action_labels.py)"


def test_action_options_cover_all_codes() -> None:
    assert [code for code, _ in list_action_options()] == declared_action_codes()
