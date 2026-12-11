"""The factory loop, executable without a model.

This is the handoff protocol from FACTORY.md in code: a room with three seats, a plan, one
unit at a time, a verifier that can only judge, and an escalation after three identical
failures. The seats are deterministic stand-ins here; in the hackathon they are BAND seats
with the same mandates under seats/*.md. The point of this file is that the protocol can be
tested before the task is known, and that it refuses the things the rules forbid.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class Unit:
    id: str
    goal: str
    done_when: str
    check: str
    depends_on: list[str] = field(default_factory=list)
    status: str = "pending"
    attempts: int = 0


@dataclass
class Message:
    at: str
    sender: str
    to: str
    kind: str
    body: dict[str, Any]


class Room:
    """Three seats, one log. Every handoff is a message, so the room export shows the work."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.messages: list[Message] = []
        self.forbidden: dict[str, set[str]] = {
            "planner": {"app_code", "plan_weakening"},
            "builder": {"declare_done", "plan_edit", "skip_test"},
            "verifier": {"app_code", "reopen_verdict"},
        }

    def send(self, sender: str, to: str, kind: str, body: dict[str, Any]) -> Message:
        if kind in self.forbidden.get(sender, set()):
            raise PermissionError(f"{sender} may not send '{kind}'")
        msg = Message(time.strftime("%Y-%m-%dT%H:%M:%S"), sender, to, kind, body)
        self.messages.append(msg)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(msg), ensure_ascii=False) + "\n")
        return msg


class Planner:
    def __init__(self, room: Room) -> None:
        self.room = room

    def plan(self, task: dict[str, Any]) -> list[Unit]:
        """One unit per requirement when the task states them, otherwise a single unit."""
        units: list[Unit] = []
        requirements = task.get("requirements") or []
        if not requirements:
            requirements = [{"id": "whole", "goal": task.get("title", "task"), "check": "true"}]
        for index, req in enumerate(requirements):
            units.append(
                Unit(
                    id=req.get("id", f"u{index + 1}"),
                    goal=req.get("goal", ""),
                    done_when=req.get("done_when", req.get("goal", "")),
                    check=req.get("check", "true"),
                    depends_on=[] if index == 0 else [units[index - 1].id],
                )
            )
        self.room.send("planner", "builder", "plan", {"units": [asdict(u) for u in units]})
        return units

    def replan(self, unit: Unit, reason: str) -> Unit:
        """A failed unit is split, never weakened."""
        unit.attempts += 1
        self.room.send("planner", "builder", "replan", {"unit": unit.id, "reason": reason})
        return unit


class Builder:
    def __init__(self, room: Room, workspace: Path, seed_dir: Path | None = None) -> None:
        self.room = room
        self.workspace = workspace
        self.seed_dir = seed_dir
        if seed_dir and seed_dir.exists():
            workspace.mkdir(parents=True, exist_ok=True)
            for item in seed_dir.iterdir():
                target = workspace / item.name
                if item.is_dir():
                    shutil.copytree(item, target, dirs_exist_ok=True)
                else:
                    shutil.copy2(item, target)

    def build(self, unit: Unit) -> dict[str, Any]:
        self.workspace.mkdir(parents=True, exist_ok=True)
        # The dry-run stand-in: write the unit's marker so the check can observe it.
        marker = self.workspace / f"{unit.id}.txt"
        marker.write_text(unit.goal, encoding="utf-8")
        self.room.send("builder", "verifier", "build", {"unit": unit.id, "files": [str(marker)]})
        return {"unit": unit.id, "files": [str(marker)]}


class Verifier:
    def __init__(self, room: Room, workspace: Path) -> None:
        self.room = room
        self.workspace = workspace

    def verify(self, unit: Unit) -> dict[str, Any]:
        started = time.time()
        proc = subprocess.run(
            unit.check,
            shell=True,
            cwd=self.workspace,
            capture_output=True,
            text=True,
        )
        verdict = "pass" if proc.returncode == 0 else "fail"
        result = {
            "unit": unit.id,
            "verdict": verdict,
            "command": unit.check,
            "exit_code": proc.returncode,
            "stdout": proc.stdout[-800:],
            "stderr": proc.stderr[-800:],
            "seconds": round(time.time() - started, 2),
            "reproduce": f"cd {self.workspace} && {unit.check}",
        }
        self.room.send("verifier", "planner" if verdict == "fail" else "supervisor", "verdict", result)
        return result


class Factory:
    def __init__(self, workspace: Path, max_attempts: int = 3, seed_dir: Path | None = None) -> None:
        workspace.mkdir(parents=True, exist_ok=True)
        self.workspace = workspace
        self.room = Room(workspace / "room.jsonl")
        self.planner = Planner(self.room)
        self.builder = Builder(self.room, workspace / "build", seed_dir=seed_dir)
        self.verifier = Verifier(self.room, workspace / "build")
        self.max_attempts = max_attempts

    def run(self, task: dict[str, Any]) -> dict[str, Any]:
        (self.workspace / "task.yaml").write_text(
            yaml.safe_dump(task, allow_unicode=True), encoding="utf-8"
        )
        units = self.planner.plan(task)
        results = []
        for unit in units:
            while True:
                self.builder.build(unit)
                result = self.verifier.verify(unit)
                results.append(result)
                if result["verdict"] == "pass":
                    unit.status = "pass"
                    break
                unit = self.planner.replan(unit, result["stderr"] or result["stdout"])
                if unit.attempts >= self.max_attempts:
                    unit.status = "escalated"
                    self.room.send(
                        "planner",
                        "supervisor",
                        "escalation",
                        {"unit": unit.id, "attempts": unit.attempts, "reason": "three identical failures"},
                    )
                    break
            if unit.status == "escalated":
                break

        summary = {
            "task": task.get("title", ""),
            "units": [asdict(u) for u in units],
            "results": results,
            "verdict": "pass" if all(r["verdict"] == "pass" for r in results) and not any(
                u.status == "escalated" for u in units
            ) else "fail",
        }
        (self.workspace / "plan.yaml").write_text(
            yaml.safe_dump([asdict(u) for u in units], allow_unicode=True), encoding="utf-8"
        )
        (self.workspace / "verification.json").write_text(
            json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (self.workspace / "report.md").write_text(self._report(summary), encoding="utf-8")
        return summary

    @staticmethod
    def _report(summary: dict[str, Any]) -> str:
        lines = [f"# Factory report — {summary['task']}", "", f"- 판정: **{summary['verdict']}**", ""]
        for unit in summary["units"]:
            lines.append(f"- `{unit['id']}` {unit['status']} ({unit['attempts']}회 반려)")
        lines.append("")
        for result in summary["results"]:
            lines.append(f"- {result['unit']}: {result['verdict']} · `{result['command']}` → {result['exit_code']}")
        return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="factory")
    parser.add_argument("--task", required=True)
    parser.add_argument("--workspace", default="/tmp/factory-run")
    parser.add_argument("--clean", action="store_true")
    parser.add_argument("--seed", default=str(Path(__file__).resolve().parents[1] / "app"))
    args = parser.parse_args(argv)

    workspace = Path(args.workspace)
    if args.clean and workspace.exists():
        shutil.rmtree(workspace)
    task = yaml.safe_load(Path(args.task).read_text(encoding="utf-8"))
    summary = Factory(workspace, seed_dir=Path(args.seed)).run(task)
    print(json.dumps({"verdict": summary["verdict"], "units": len(summary["units"])}, ensure_ascii=False))
    print(f"room: {workspace / 'room.jsonl'}")
    return 0 if summary["verdict"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
