import subprocess
import json
import sys
import uuid
import time
from datetime import datetime
from pathlib import Path
from sqlalchemy.orm import Session
from app.models.test_result import TestResult

import os

TESTS_DIR = Path(__file__).parent.parent.parent / "tests"
# Use /tmp on cloud environments (ephemeral FS), local reports/ otherwise
REPORTS_DIR = Path(os.environ.get("REPORTS_DIR", str(Path(__file__).parent.parent.parent / "reports")))
PYTHON = sys.executable


def discover_tests() -> list[dict]:
    result = subprocess.run(
        [PYTHON, "-m", "pytest", str(TESTS_DIR), "--collect-only", "-q", "--no-header"],
        capture_output=True,
        text=True,
        cwd=str(TESTS_DIR.parent),
    )
    tests = []
    for line in result.stdout.splitlines():
        line = line.strip()
        if "::" in line and not line.startswith("=") and not line.startswith("<"):
            parts = line.split("::")
            tests.append({
                "id": line,
                "file": parts[0],
                "name": "::".join(parts[1:]),
                "full_id": line,
            })
    return tests


def run_single_test(node_id: str) -> str:
    """Run one specific test node (e.g. tests/test_sample.py::TestMath::test_add)."""
    return run_tests(test_ids=[node_id])


def run_tests(test_ids: list[str] | None = None) -> str:
    """Run pytest, save results to DB independently, return run_id."""
    from app.database.db import SessionLocal

    run_id = str(uuid.uuid4())
    REPORTS_DIR.mkdir(exist_ok=True)
    report_path = REPORTS_DIR / f"{run_id}.json"

    cmd = [
        PYTHON, "-m", "pytest",
        str(TESTS_DIR),
        "--json-report",
        f"--json-report-file={report_path}",
        "--tb=short",
        "-v",
        "--no-header",
        "-p", "no:cacheprovider",
    ]

    if test_ids:
        cmd.extend(test_ids)

    subprocess.run(cmd, capture_output=True, text=True, cwd=str(TESTS_DIR.parent))

    db = SessionLocal()
    try:
        _parse_and_save(db, run_id, report_path)
    finally:
        db.close()

    return run_id


def _parse_and_save(db: Session, run_id: str, report_path: Path):
    if not report_path.exists():
        _save_error(db, run_id, "Test run failed — no report generated")
        return

    with open(report_path) as f:
        report = json.load(f)

    tests = report.get("tests", [])
    if not tests:
        _save_error(db, run_id, "No tests were collected")
        return

    for t in tests:
        node_id = t.get("nodeid", "unknown")
        outcome = t.get("outcome", "error")
        duration = t.get("duration", 0.0)

        status_map = {"passed": "passed", "failed": "failed", "error": "error", "skipped": "skipped"}
        status = status_map.get(outcome, "error")

        error_msg = None
        if outcome in ("failed", "error"):
            call = t.get("call", {})
            error_msg = call.get("longrepr", None)
            if not error_msg:
                setup = t.get("setup", {})
                error_msg = setup.get("longrepr", None)

        record = TestResult(
            test_name=node_id,
            status=status,
            execution_time=round(duration, 4),
            error_message=str(error_msg)[:2000] if error_msg else None,
            created_at=datetime.utcnow(),
            run_id=run_id,
        )
        db.add(record)

    db.commit()


def _save_error(db: Session, run_id: str, message: str):
    record = TestResult(
        test_name="Test Runner",
        status="error",
        execution_time=0,
        error_message=message,
        created_at=datetime.utcnow(),
        run_id=run_id,
    )
    db.add(record)
    db.commit()
