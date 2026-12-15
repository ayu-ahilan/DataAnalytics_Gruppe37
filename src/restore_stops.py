"""Restore the raw table `stops` from the Moodle parts.

The full database (1.6 GB) is too large for Moodle (max. 100 MB per file).
The materials ZIP therefore contains a slim database with the tables that the
notebooks 03-05 need (stations, weather, analysis, load_log). The raw train
stops are submitted in parts (two weeks each):

    materials_group_37_raw_stops_part_1.zip  ->  stops_part_1.sqlite
    materials_group_37_raw_stops_part_2.zip  ->  stops_part_2.sqlite
    materials_group_37_raw_stops_part_3.zip  ->  stops_part_3.sqlite

Unzip the parts into data/ and run (from the project folder):

    python -m src.restore_stops

Afterwards notebooks 01 and 02 can be run again as well.
"""
import sqlite3
from pathlib import Path

from . import config

STOPS_DDL = """
CREATE TABLE IF NOT EXISTS stops (
    operating_day TEXT, trip_id TEXT, operator TEXT, line TEXT, train_type TEXT,
    bpuic INTEGER, stop_name TEXT, arr_scheduled TEXT, arr_actual TEXT, arr_status TEXT,
    dep_scheduled TEXT, dep_actual TEXT, dep_status TEXT, arr_delay_min REAL,
    dep_delay_min REAL, cancelled INTEGER, extra_trip INTEGER
)"""


def main():
    data = Path(config.DB_PATH).parent
    parts = sorted(data.glob("stops_part_*.sqlite"))
    if not parts:
        raise SystemExit(f"No stops_part_*.sqlite found in {data}")
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute(STOPS_DDL)
    if conn.execute("SELECT COUNT(*) FROM stops").fetchone()[0]:
        raise SystemExit("Table stops is not empty - nothing restored.")
    for p in parts:
        conn.execute("ATTACH DATABASE ? AS part", (str(p),))
        n = conn.execute("INSERT INTO stops SELECT * FROM part.stops").rowcount
        conn.commit()
        conn.execute("DETACH DATABASE part")
        print(f"{p.name}: {n:,} rows")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_stops_bpuic ON stops(bpuic)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_stops_day ON stops(operating_day)")
    conn.commit()
    print("stops restored:", f"{conn.execute('SELECT COUNT(*) FROM stops').fetchone()[0]:,} rows")


if __name__ == "__main__":
    main()
