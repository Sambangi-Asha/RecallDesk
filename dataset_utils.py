
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent

DATASET_PATH = (
    ROOT / "data" /
    "RecallDesk_Synthetic_Support_Tickets_50.csv"
)

def load_dataset():

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            "Customer support dataset not found."
        )

    return pd.read_csv(DATASET_PATH).fillna("")

def get_customers():

    # Preserve existing demo customers
    customers = {
        "C001": "Priya Sharma",
        "C002": "Rahul Kumar"
    }

    df = load_dataset()

    profiles = df[
        ["customer_id", "customer_name"]
    ].drop_duplicates()

    for _, row in profiles.iterrows():

        customers[str(row["customer_id"])] = str(
            row["customer_name"]
        )

    return customers

def get_customer_tickets(customer_id):

    df = load_dataset()

    tickets = df[
        df["customer_id"].astype(str) == str(customer_id)
    ].copy()

    return tickets

def get_dataset_statistics():

    df = load_dataset()

    return {
        "total_tickets": len(df),
        "dataset_customers": df["customer_id"].nunique(),
        "total_customers": len(get_customers()),
        "resolution_distribution": (
            df["resolution_status"]
            .value_counts()
            .to_dict()
        )
    }