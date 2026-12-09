import os
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

INPUT_FILE = os.getenv("INPUT_EXCEL", "daily_logs.xlsx")
OUTPUT_FILE = os.getenv("OUTPUT_CSV", "consolidated_logs.csv")
NODE_PREFIX = os.getenv("NODE_PREFIX", "NODE").upper()

TARGET_COLUMNS = [
    "REGION", "NODE_ID", "HUB_ID", "IN_SYSTEM", "LOCAL_RECORDING",
    "CHECK_1", "CHECK_2", "CHECK_3",
    "OPERATOR_NOTES", "ACTION_ITEM", "STATUS", "IN_VMS"
]

# Maps legacy/inconsistent sheet headers to standardized schema
COLUMN_MAPPING = {
    "NODE_ID_TYPO": "NODE_ID",
    "IN SYSTEM": "IN_SYSTEM",
    "IN VMS": "IN_VMS",
    "REPORT": "OPERATOR_NOTES",
    "08:30 AM": "CHECK_1",
    "08:30:00": "CHECK_1",
    "12:00:00": "CHECK_2",
    "MIDDAY": "CHECK_2",
    "17:00:00": "CHECK_2",
    "END OF SHIFT": "CHECK_3",
    "END OF DAY": "CHECK_3",
    "22:00:00": "CHECK_3",
}

# Custom non-standard sheet names (e.g., holidays)
SPECIAL_DATES = {
    "HOLIDAY_DEC25": "2025-12-25",
    "HOLIDAY_JAN01": "2026-01-01",
}


def standardize_date(sheet_name: str):
    s = sheet_name.strip()
    if s.upper() in SPECIAL_DATES:
        return SPECIAL_DATES[s.upper()]
    if any(word in s.upper() for word in ["SHEET", "COPY", "TEMPLATE", "DRAFT"]):
        return None
    if "-" in s:
        for fmt in ("%d-%m-%Y", "%d-%m-%y"):
            try:
                return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
            except ValueError:
                pass
        return None
    if s.isdigit():
        if len(s) == 8:
            fmt, text = "%d%m%Y", s
        elif len(s) == 7:
            fmt, text = "%d%m%Y", "0" + s
        elif len(s) == 6:
            fmt, text = "%d%m%y", s
        elif len(s) == 5:
            fmt, text = "%d%m%y", "0" + s
        else:
            return None
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            return None
    return None


def clean_sheet(df_raw: pd.DataFrame, date_str: str) -> pd.DataFrame:
    df = df_raw.copy()
    df.columns = [str(c).strip().upper() for c in df.columns]
    valid_cols = [c for c in df.columns if not c.startswith("UNNAMED") and c != ""]
    df = df[valid_cols].rename(columns=COLUMN_MAPPING)
    df = df.loc[:, ~df.columns.duplicated()]

    for col in TARGET_COLUMNS:
        if col not in df.columns:
            df[col] = None

    df = df[TARGET_COLUMNS].dropna(subset=["REGION", "NODE_ID"], how="all")
    df.insert(0, "LOG_DATE", date_str)
    return df


def classify_root_cause(row) -> str:
    if not row["IS_FAILURE"]:
        return "NO FAILURE"
    if pd.isna(row["OPERATOR_NOTES"]):
        return "UNSPECIFIED"

    c = str(row["OPERATOR_NOTES"]).strip().upper()
    if c in ("", "NAN", "NONE"):
        return "UNSPECIFIED"
    if any(k in c for k in ["POWER", "ELECTR", "TRANSFORMER", "UTILITY", "VOLTAGE", "OUTAGE", "PSU"]):
        return "POWER / ELECTRICAL"
    if any(k in c for k in ["NOT ADDED", "PENDING", "NOT INSTALLED", "DECOMMISSIONED"]):
        return "PENDING / NOT PROVISIONED"
    if any(k in c for k in ["FIBER", "FO", "PTP", "LINK", "UNREACHABLE", "MICROWAVE", "SWITCH", "NETWORK", "PING", "LOS"]):
        return "NETWORK / LINK"
    if any(k in c for k in ["ROADWORK", "CONSTRUCTION", "REMOVED", "ACCIDENT", "TRIMMING"]):
        return "CIVIL WORKS / EXTERNAL"
    if any(k in c for k in ["CAMERA", "PTZ", "HARDWARE", "DAMAGED", "MAINTENANCE", "REBOOT"]):
        return "HARDWARE / MAINTENANCE"
    return "OTHER"


def main():
    print(f"Loading workbook: {INPUT_FILE}...")
    xls = pd.ExcelFile(INPUT_FILE)

    sheets_by_date = {}
    for sheet in xls.sheet_names:
        std_date = standardize_date(sheet)
        if std_date:
            sheets_by_date[std_date] = sheet

    print(f"Processing {len(sheets_by_date)} valid daily sheets...")
    frames = [
        clean_sheet(pd.read_excel(xls, sheet_name=sheet), date_str)
        for date_str, sheet in sorted(sheets_by_date.items())
    ]

    df_final = pd.concat(frames, ignore_index=True)
    df_final["REGION"] = df_final["REGION"].astype(str).str.strip().str.upper()
    df_final["NODE_ID"] = df_final["NODE_ID"].astype(str).str.strip().str.upper()
    df_final = df_final[df_final["NODE_ID"].str.startswith(NODE_PREFIX)]

    df_final["IS_FAILURE"] = (
        (df_final["CHECK_1"].astype(str).str.strip().str.upper() == "NO") |
        (df_final["CHECK_2"].astype(str).str.strip().str.upper() == "NO") |
        (df_final["CHECK_3"].astype(str).str.strip().str.upper() == "NO")
    )
    df_final["FAILURE_CATEGORY"] = df_final.apply(classify_root_cause, axis=1)

    df_final.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"ETL complete. Saved {len(df_final):,} rows to {OUTPUT_FILE}.")
    print("\n--- FAILURE ROOT-CAUSE SUMMARY ---")
    print(df_final[df_final["IS_FAILURE"]]["FAILURE_CATEGORY"].value_counts())


if __name__ == "__main__":
    main()