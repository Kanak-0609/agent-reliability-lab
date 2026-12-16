import sqlite3
import time
from pathlib import Path

from arl.report import summarize
from arl.runner import CaseResult

DB_PATH = Path("arl.db")


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        '''CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT, suite TEXT, agent TEXT,
            total INTEGER, passed INTEGER, pass_rate REAL, avg_latency_ms REAL)'''
    )
    conn.execute(
        '''CREATE TABLE IF NOT EXISTS case_results (
            run_id INTEGER, case_id TEXT, category TEXT, passed INTEGER,
            latency_ms REAL, output TEXT, failures TEXT)'''
    )
    return conn


def save_run(suite_name: str, agent_name: str, results: list[CaseResult], path: Path = DB_PATH) -> int:
    s = summarize(results)
    conn = connect(path)
    try:
        cur = conn.execute(
            "INSERT INTO runs (created_at, suite, agent, total, passed, pass_rate, avg_latency_ms) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (time.strftime("%Y-%m-%d %H:%M:%S"), suite_name, agent_name,
             s["total"], s["passed"], s["pass_rate"], s["avg_latency_ms"]),
        )
        run_id = cur.lastrowid
        for r in results:
            conn.execute(
                "INSERT INTO case_results VALUES (?, ?, ?, ?, ?, ?, ?)",
                (run_id, r.case_id, r.category, int(r.passed), r.latency_ms, r.output, "; ".join(r.failures)),
            )
        conn.commit()
        return run_id
    finally:
        conn.close()


def list_runs(limit: int = 10, path: Path = DB_PATH) -> list[dict]:
    conn = connect(path)
    try:
        rows = conn.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_case_results(run_id: int, path: Path = DB_PATH) -> list[dict]:
    conn = connect(path)
    try:
        rows = conn.execute("SELECT * FROM case_results WHERE run_id = ?", (run_id,)).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
