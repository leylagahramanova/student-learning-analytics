import psycopg2
import json
from dotenv import load_dotenv
from pathlib import Path
from openpyxl import load_workbook

load_dotenv(Path(__file__).with_name(".env"))


def get_connection():
    return psycopg2.connect(
        dbname="analystmind",
        user="postgres",
        host="localhost",
        port=5432,
    )


def load_students_details():
    conn = get_connection()
    cursor = conn.cursor()

    file_path = Path(__file__).with_name("StudentDetails.json")

    with open(file_path, encoding="utf-8") as f:
        students = json.load(f)

        for student in students:
            cursor.execute("""
                INSERT INTO student_details
                    (id, name, contact_number, email_id, school_id, grade)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (id) DO NOTHING
            """, (
                student["id"],
                student.get("name"),
                student.get("contact_number"),
                student.get("email_id"),
                student.get("school_id"),
                student.get("grade"),
            ))

    conn.commit()
    cursor.close()
    conn.close()


def load_performance_input():
    conn = get_connection()
    curr = conn.cursor()

    file_path_2 = Path(__file__).with_name("PerformanceInput.json")

    with open(file_path_2, encoding="utf-8") as f:
        data = json.load(f)

        for row in data:
            curr.execute("""
                INSERT INTO performance_input
                    (attempt_id, child_id, school_id, submitted_at, status)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (attempt_id) DO NOTHING
            """, (
                row.get("id"),
                row.get("child_id"),
                row.get("school_id"),
                row.get("submitted_at"),
                row.get("status"),
            ))

    conn.commit()
    curr.close()
    conn.close()


def load_performance_metrics():
    conn = get_connection()
    curr = conn.cursor()
    file_path_3 = Path(__file__).with_name("PerformanceMetrics.json")
    with open(file_path_3, encoding="utf-8") as f:
        data = json.load(f)
        for row in data:
            curr.execute("""INSERT INTO performance_metrics
                         (metric_id,input_id,processed_date,wpm,wepm,pronunciation,fluency,noise)
                           values(%s,%s,%s,%s,%s,%s,%s,%s)
                           on conflict (metric_id) do nothing""",
                         (
                             row.get('id'),
                             row.get('input_id'),
                             row.get('processed_date'),
                             row.get('wpm'),
                             row.get('wcpm'),
                             row.get('pronunciation'),
                             row.get('fluency'),
                             row.get('noise')
                         )
                         )
    conn.commit()
    curr.close()
    conn.close()


def load_from_response():
    conn = get_connection()
    curr = conn.cursor()

    file_path_4 = Path(__file__).with_name("Analyst_Mind_Project 1.xlsx")

    workbook = load_workbook(file_path_4, data_only=True)
    worksheet = workbook["FormResponse"]

    rows = worksheet.values
    headers = next(rows)

    for values in rows:
        row = dict(zip(headers, values))

        curr.execute("""
            INSERT INTO form_responses
                (form_submission_date, school_id, school_name, city,
                 state, contact_number, email_id, no_of_students)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (school_id) DO NOTHING
        """, (
            row.get('form_submission_date'),
            row.get('school_id'),
            row.get('school_name'),
            row.get('city'),
            row.get('state'),
            row.get('contact_number'),
            row.get('email_id'),
            row.get('no_of_students')
        ))

    conn.commit()
    curr.close()
    conn.close()
    workbook.close()

    print("Data loaded successfully into form_responses table")


if __name__ == "__main__":
    load_students_details()
    load_performance_input()
    load_performance_metrics()
    load_from_response()

    print("All four loads completed successfully.")
