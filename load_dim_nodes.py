import io
import os
import re
import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()

COORDS_FILE = os.getenv("COORDS_EXCEL", "node_locations.xlsx")
COORDS_SHEET = os.getenv("COORDS_SHEET", "node_coordinates")


def parse_coordinate(val):
    s = str(val).strip().upper().lstrip(",").strip()

    # Case 1: Degrees, Minutes, Seconds (DMS) e.g. 20°40'46.00"N
    m_dms = re.match(r'^(\d+)\s*[°º]\s*(\d+)\s*[\'’]\s*(\d+(?:\.\d+)?)\s*["”]\s*([NSEW])?$', s)
    if m_dms:
        deg, mins, sec, hemi = (
            float(m_dms.group(1)),
            float(m_dms.group(2)),
            float(m_dms.group(3)),
            m_dms.group(4),
        )
        num = deg + mins / 60.0 + sec / 3600.0
        return round(-abs(num) if hemi in ("S", "W") else num, 6)

    # Case 2: Decimal with N/S/E/W or missing decimal point
    m_dec = re.match(r'^([+-]?\d+(?:\.\d+)?)\s*([NSEW])?$', s)
    if m_dec:
        num = float(m_dec.group(1))
        hemi = m_dec.group(2)
        while abs(num) > 180:
            num /= 10.0
        return round(-abs(num) if hemi in ("S", "W") else num, 6)

    return None


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def main():
    df = pd.read_excel(COORDS_FILE, sheet_name=COORDS_SHEET)

    dim_nodes = pd.DataFrame({
        "node_id": df["NODE_ID"].astype(str).str.strip().str.upper(),
        "primary_hub": df["HUB_ID"].astype(str).str.strip().str.upper(),
        "latitude": df["RAW_LAT"].apply(parse_coordinate),
        "longitude": df["RAW_LON"].apply(parse_coordinate),
    }).drop_duplicates(subset=["node_id"])

    print(f"Nodes parsed: {len(dim_nodes)} | Null coordinates: {dim_nodes['latitude'].isna().sum()}")

    buffer = io.StringIO()
    dim_nodes.to_csv(buffer, index=False, header=True)
    buffer.seek(0)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE dim_nodes;")
            cur.copy_expert(
                "COPY dim_nodes (node_id, primary_hub, latitude, longitude) FROM STDIN WITH (FORMAT CSV, HEADER TRUE);",
                buffer,
            )
            print("Dimension table dim_nodes loaded successfully.")


if __name__ == "__main__":
    main()