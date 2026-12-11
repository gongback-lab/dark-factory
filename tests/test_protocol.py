import json
from pathlib import Path

import pytest

from runner.factory import Factory, Room


def test_verifier_cannot_write_code(tmp_path: Path) -> None:
    room = Room(tmp_path / "room.jsonl")
    with pytest.raises(PermissionError):
        room.send("verifier", "builder", "app_code", {"file": "app.py"})


def test_builder_cannot_declare_done(tmp_path: Path) -> None:
    room = Room(tmp_path / "room.jsonl")
    with pytest.raises(PermissionError):
        room.send("builder", "verifier", "declare_done", {})


def test_pass_path(tmp_path: Path) -> None:
    summary = Factory(tmp_path, seed_dir=Path("app")).run(
        {
            "title": "add",
            "requirements": [
                {"id": "u1", "goal": "add", "check": "python3 app.py 2 + 3 | grep -qx 5"}
            ],
        }
    )
    assert summary["verdict"] == "pass"
    assert (tmp_path / "room.jsonl").exists()


def test_three_failures_escalate(tmp_path: Path) -> None:
    summary = Factory(tmp_path, seed_dir=Path("app"), max_attempts=3).run(
        {
            "title": "divide",
            "requirements": [
                {"id": "u1", "goal": "divide", "check": "python3 app.py 1 / 0; test $? -eq 2"}
            ],
        }
    )
    assert summary["verdict"] == "fail"
    lines = [json.loads(l) for l in (tmp_path / "room.jsonl").read_text(encoding="utf-8").splitlines()]
    escalations = [l for l in lines if l["kind"] == "escalation"]
    assert len(escalations) == 1
    assert escalations[0]["body"]["attempts"] == 3
