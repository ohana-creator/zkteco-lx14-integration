"""
zkteco-toolkit — generate_csv.py
Connects to a ZKTeco device via USB and exports raw attendance
records to a CSV file.

Usage:
    python3 generate_csv.py
    python3 generate_csv.py --month 2026-05
    python3 generate_csv.py --output custom_name.csv

Requirements:
    pip install pyzk
"""

import csv
import argparse
import os
from datetime import datetime
from zk import ZK

# ─────────────────────────────────────────────
# CONFIGURATION — edit these values
# ─────────────────────────────────────────────
DEVICE_IP   = ''      # leave empty for USB
DEVICE_PORT = 4370
OUTPUT_DIR  = 'output'


def fetch_from_device():
    print("Connecting to device...")
    zk = ZK(DEVICE_IP, port=DEVICE_PORT, timeout=10)
    conn = None
    try:
        conn = zk.connect()
        conn.disable_device()
        print("Connected.")

        users       = {u.user_id: u.name for u in conn.get_users()}
        attendances = conn.get_attendance()

        print(f"  {len(users)} users found")
        print(f"  {len(attendances)} attendance records found")
        return users, attendances

    finally:
        if conn:
            conn.enable_device()
            conn.disconnect()
            print("Disconnected.")


def export_csv(users, attendances, output_path, year=None, month=None):
    rows = []
    for att in attendances:
        ts = att.timestamp

        # Filter by month if provided
        if year and month:
            if ts.year != year or ts.month != month:
                continue

        rows.append({
            'user_id':   att.user_id,
            'name':      users.get(att.user_id, ''),
            'date':      ts.strftime('%Y-%m-%d'),
            'time':      ts.strftime('%H:%M:%S'),
            'weekday':   ts.strftime('%A'),
            'timestamp': ts.strftime('%Y-%m-%d %H:%M:%S'),
        })

    # Sort by user then timestamp
    rows.sort(key=lambda r: (r['user_id'], r['timestamp']))

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['user_id', 'name', 'date', 'time', 'weekday', 'timestamp'])
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n{len(rows)} records exported to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='ZKTeco CSV exporter')
    parser.add_argument('--month',  type=str, help='Filter by month YYYY-MM (default: all records)')
    parser.add_argument('--output', type=str, help='Output CSV filename (optional)')
    args = parser.parse_args()

    year, month = None, None
    if args.month:
        year, month = map(int, args.month.split('-'))

    if args.output:
        output_path = args.output
    elif args.month:
        output_path = os.path.join(OUTPUT_DIR, f"attendance_{args.month}.csv")
    else:
        output_path = os.path.join(OUTPUT_DIR, f"attendance_all_{datetime.now().strftime('%Y%m%d')}.csv")

    users, attendances = fetch_from_device()
    export_csv(users, attendances, output_path, year, month)


if __name__ == '__main__':
    main()
