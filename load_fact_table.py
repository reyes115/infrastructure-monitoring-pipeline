import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

CSV_FILE = os.getenv("OUTPUT_CSV", "consolidated_logs.csv")


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def main():
    sql_copy = """
    COPY fact_node_logs (
        log_date, region, node_id, hub_id, in_system, local_recording,
        check_1, check_2, check_3, operator_notes, action_item, status,
        in_vms, is_failure, failure_category
    )
    FROM STDIN WITH (FORMAT CSV, HEADER TRUE, DELIMITER ',', ENCODING 'UTF8');
    """

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE fact_node_logs RESTART IDENTITY;")
            print(f"Bulk-loading {CSV_FILE} into PostgreSQL...")
            with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
                cur.copy_expert(sql_copy, f)

            cur.execute("SELECT COUNT(*) FROM fact_node_logs;")
            total = cur.fetchone()[0]
            print(f"Load complete. Total rows in fact_node_logs: {total:,}")


if __name__ == "__main__":
    main()