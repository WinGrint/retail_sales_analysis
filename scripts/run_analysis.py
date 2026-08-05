# -*- coding: utf-8 -*-
"""执行 sql/ 目录下的脚本, 并把每条 SELECT 结果导出到 output/。

运行: python scripts/run_analysis.py
输出: data/retail.db + output/*.csv
"""
import csv
import re
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "retail.db"
SQL_DIR = ROOT / "sql"
OUT_DIR = ROOT / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def write_csv(path, headers, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  已导出: {path.name} ({len(rows)} 行)")


def is_query(stmt):
    """去掉行首注释后判断是否为 SELECT/WITH 查询。"""
    lines = [ln for ln in stmt.splitlines() if not ln.strip().startswith("--")]
    return bool(re.match(r"(?is)^\s*(select|with)", "\n".join(lines)))


def run_file(conn, path):
    sql = path.read_text(encoding="utf-8")
    statements = [s.strip() for s in re.split(r";\s*\n", sql) if s.strip()]
    pending_name = None
    for stmt in statements:
        m = re.search(r"-- OUTPUT:\s*(\S+)", stmt)
        if m:
            pending_name = m.group(1)
        if is_query(stmt):
            cur = conn.execute(stmt)
            headers = [d[0] for d in cur.description]
            rows = cur.fetchall()
            if pending_name:
                write_csv(OUT_DIR / pending_name, headers, rows)
            else:
                print(f"  查询结果({len(rows)} 行, 未导出):")
                for r in rows[:5]:
                    print("   ", r)
            pending_name = None
        else:
            conn.execute(stmt)
            pending_name = None
    conn.commit()


def load_raw_csv(conn):
    """把 data/retail_orders_raw.csv 导入 retail_orders_raw 表。"""
    path = ROOT / "data" / "retail_orders_raw.csv"
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        headers = next(reader)
        placeholders = ",".join("?" * len(headers))
        conn.executemany(
            f"INSERT INTO retail_orders_raw VALUES ({placeholders})",
            (tuple(None if v == "" else v for v in row) for row in reader),
        )
    conn.commit()
    print(f"  已导入: {path.name}")


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(str(DB_PATH))
    try:
        for f in sorted(SQL_DIR.glob("*.sql")):
            print(f"执行: {f.name}")
            run_file(conn, f)
            if f.name == "01_create_tables.sql":
                load_raw_csv(conn)
    finally:
        conn.close()
    print(f"\n数据库: {DB_PATH}")
    print(f"结果目录: {OUT_DIR}")


if __name__ == "__main__":
    main()
