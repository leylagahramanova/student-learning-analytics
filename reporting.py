from contextlib import closing
from pathlib import Path
import re

import gspread
import os
from ETL import get_connection


SHEET_URL = os.getenv("SHEET_URL", "")

METRICS = """
    COUNT(DISTINCT s.id) AS registered_users,
    COUNT(DISTINCT i.attempt_id) AS cmf_submitted,
    COUNT(DISTINCT i.attempt_id) FILTER (
        WHERE i.status = 'Processed'
    ) AS cmf_successful,
    ROUND(AVG(m.wpm)::numeric, 2)::float AS avg_wpm,
    ROUND(AVG(m.wepm)::numeric, 2)::float AS avg_wcpm,
    ROUND(AVG(m.pronunciation)::numeric, 2)::float AS avg_pronunciation,
    ROUND(AVG(m.fluency)::numeric, 2)::float AS avg_fluency
"""

Schoolwise_report = f"""
    SELECT f.school_id, f.school_name, f.no_of_students AS total_students,
           {METRICS}
    FROM form_responses f
    LEFT JOIN student_details s ON s.school_id = f.school_id
    LEFT JOIN performance_input i ON i.child_id = s.id
    LEFT JOIN performance_metrics m ON m.input_id = i.attempt_id
    GROUP BY f.school_id, f.school_name, f.no_of_students
    ORDER BY f.school_id
"""

Gradewise_report = f"""
    SELECT s.grade, {METRICS}
    FROM student_details s
    LEFT JOIN performance_input i ON i.child_id = s.id
    LEFT JOIN performance_metrics m ON m.input_id = i.attempt_id
    GROUP BY s.grade
    ORDER BY s.grade
"""


def generate_reports():
    conn = get_connection()
    reports = {}
    with closing(conn), conn.cursor() as cursor:
        conn.set_session(readonly=True, isolation_level="REPEATABLE READ")
        for title, query in [
            ("School_wise_report", Schoolwise_report),
            ("gradewise_report", Gradewise_report),
        ]:
            cursor.execute(query)
            headers = [column.name for column in cursor.description]
            reports[title] = [headers] + [
                ["" if value is None else value for value in row]
                for row in cursor.fetchall()
            ]
    return reports


def generate_and_push_report():
    url = SHEET_URL.strip() or input("Paste your Google Sheets URL: ").strip()
    match = re.match(r"https://docs[.]google[.]com/spreadsheets/d/([\w-]+)",
                     url)
    if not match:
        raise SystemExit("Use the full Google Sheets URL from your browser.")

    reports = generate_reports()
    key = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    client = gspread.service_account(filename=key) if key else gspread.service_account()
    book = client.open_by_key(match.group(1))
    updates = []
    for title, rows in reports.items():
        worksheet = book.worksheet(title)
        width = len(rows[0])
        last_column = gspread.utils.rowcol_to_a1(1, width)[:-1]
        previous = worksheet.get(f"A1:{last_column}")
        padding = [[""] * width for _ in range(len(previous) - len(rows))]
        updates.append({"range": f"'{title}'!A1", "values": rows + padding})

    book.values_batch_update({"valueInputOption": "RAW", "data": updates})
    print("School and grade reports updated successfully.")


if __name__ == "__main__":
    generate_and_push_report()
