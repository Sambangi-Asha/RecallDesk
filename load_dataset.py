
import json
import time
from pathlib import Path

import pandas as pd

from agent import get_bank_id, memory_writes_enabled, store_customer_memory


# ==========================================
# 1. Dataset Configuration
# ==========================================

ROOT = Path(__file__).resolve().parent

DATASET_PATH = (
    ROOT / "data" /
    "RecallDesk_Synthetic_Support_Tickets_50.csv"
)

PROGRESS_PATH = ROOT / "data" / "import_progress.json"


# ==========================================
# 2. Load and Validate Dataset
# ==========================================

if not DATASET_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {DATASET_PATH}"
    )

df = pd.read_csv(DATASET_PATH).fillna("")

required_columns = [
    "customer_id",
    "customer_name",
    "ticket_id",
    "ticket_date",
    "complaint",
    "solution",
    "resolution_status",
    "customer_preferences",
    "customer_feedback"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing columns: {missing_columns}"
    )

if df["ticket_id"].duplicated().any():
    raise ValueError("Duplicate ticket IDs found")

for col in required_columns:
    if df[col].astype(str).str.strip().eq("").any():
        raise ValueError(
            f"Empty required values in: {col}"
        )

df["ticket_date"] = pd.to_datetime(
    df["ticket_date"],
    errors="raise"
)

df = df.sort_values(
    ["customer_id", "ticket_date"]
)


# ==========================================
# 3. Load Previous Import Progress
# ==========================================

if PROGRESS_PATH.exists():

    with open(
        PROGRESS_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        imported_tickets = set(json.load(file))

else:

    imported_tickets = set()


def save_progress():

    temporary_path = PROGRESS_PATH.with_suffix(".tmp")

    with open(
        temporary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            sorted(imported_tickets),
            file,
            indent=4
        )

    temporary_path.replace(PROGRESS_PATH)


# ==========================================
# 4. Import Historical Customer Memories
# ==========================================

def main():
    if not memory_writes_enabled():
        print("Read-only mode. Skipping the customer memory import.")
        return

    success_count = 0
    skipped_count = 0
    failed_count = 0

    failed_tickets = []

    print("=" * 65)
    print("RECALLDESK - DATASET MEMORY IMPORT")
    print("=" * 65)

    print(f"Total tickets: {len(df)}")

    print(
        f"Unique customers: "
        f"{df['customer_id'].nunique()}"
    )

    print("-" * 65)

    for index, (_, row) in enumerate(
        df.iterrows(),
        start=1
    ):

        customer_id = str(row["customer_id"])
        ticket_id = str(row["ticket_id"])

        # Prevent repeated imports
        if ticket_id in imported_tickets:

            skipped_count += 1

            print(
                f"[{index}/{len(df)}] "
                f"SKIPPED: {ticket_id}"
            )

            continue

        ticket_date = row["ticket_date"].strftime(
            "%Y-%m-%d"
        )

        # Historical information only
        memory_content = f"""
Historical e-commerce customer support ticket.

Customer ID: {customer_id}
Customer Name: {row['customer_name']}
Ticket ID: {ticket_id}
Ticket Date: {ticket_date}

Customer Complaint:
{row['complaint']}

Recorded Support Action:
{row['solution']}

Resolution Status:
{row['resolution_status']}

Customer Preferences:
{row['customer_preferences']}

Customer Feedback:
{row['customer_feedback']}

This is a historical support record.
The recorded support action must be interpreted
together with the resolution status.
Do not assume pending or unresolved issues
were successfully resolved.
"""

        try:

            store_customer_memory(
                customer_id,
                memory_content
            )

        except Exception:

            failed_count += 1
            failed_tickets.append(ticket_id)

            print(
                f"[{index}/{len(df)}] "
                f"FAILED: {ticket_id}"
            )

            print("Save could not be confirmed. Check the bank before retrying.")

            continue

        imported_tickets.add(ticket_id)

        # store_customer_memory validates the receipt before returning.
        save_progress()

        success_count += 1

        print(
            f"[{index}/{len(df)}] "
            f"IMPORTED: {ticket_id} | "
            f"{get_bank_id(customer_id)}"
        )

        time.sleep(0.5)


    # ==========================================
    # 5. Final Import Report
    # ==========================================

    print("\n" + "=" * 65)
    print("DATASET IMPORT SUMMARY")
    print("=" * 65)

    print(f"Total tickets:       {len(df)}")
    print(f"Imported this run:   {success_count}")
    print(f"Already imported:    {skipped_count}")
    print(f"Failed imports:      {failed_count}")

    print(
        f"Customer banks:      "
        f"{df['customer_id'].nunique()}"
    )

    if failed_tickets:

        print("\nFailed ticket IDs:")

        for ticket_id in failed_tickets:
            print(f"- {ticket_id}")

        print("\nIMPORT COMPLETED WITH ERRORS")

    else:

        print("\nDATASET IMPORT COMPLETED SUCCESSFULLY")

    print("=" * 65)


if __name__ == "__main__":
    main()
