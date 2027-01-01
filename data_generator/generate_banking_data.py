"""Generate deterministic synthetic banking source files for the Snowflake ELT demo."""
from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIRST_NAMES = ["Avery", "Jordan", "Morgan", "Riley", "Taylor", "Casey", "Quinn", "Cameron"]
LAST_NAMES = ["Patel", "Morgan", "Reed", "Kim", "Rivera", "Shah", "Nguyen", "Brooks"]
ACCOUNT_TYPES = ["checking", "savings", "credit"]
ACCOUNT_STATUSES = ["active", "dormant", "closed"]
TXN_TYPES = ["deposit", "withdrawal", "card_purchase", "transfer"]
TXN_STATUSES = ["posted", "pending", "reversed", "failed"]


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def generate(output_dir: Path, customers_n: int, accounts_n: int, transactions_n: int, seed: int) -> None:
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    base = datetime(2025, 1, 1, tzinfo=timezone.utc)

    customers = []
    for i in range(1, customers_n + 1):
        created = base + timedelta(days=rng.randrange(0, 365))
        customers.append({
            "customer_id": f"C{i:06d}",
            "first_name": rng.choice(FIRST_NAMES),
            "last_name": rng.choice(LAST_NAMES),
            "email": f"customer{i:06d}@example.test",
            "customer_status": rng.choice(["active", "active", "active", "review"]),
            "created_at": created.isoformat(),
            "updated_at": (created + timedelta(days=rng.randrange(0, 30))).isoformat(),
        })
    write_csv(output_dir / "customers.csv", list(customers[0]) if customers else ["customer_id", "first_name", "last_name", "email", "customer_status", "created_at", "updated_at"], customers)

    accounts = []
    for i in range(1, accounts_n + 1):
        opened = base + timedelta(days=rng.randrange(0, 400))
        accounts.append({
            "account_id": f"A{i:07d}",
            "customer_id": f"C{rng.randint(1, customers_n):06d}",
            "account_type": rng.choice(ACCOUNT_TYPES),
            "account_status": rng.choice(ACCOUNT_STATUSES),
            "opened_at": opened.isoformat(),
            "currency": "USD",
        })
    write_csv(output_dir / "accounts.csv", list(accounts[0]) if accounts else ["account_id", "customer_id", "account_type", "account_status", "opened_at", "currency"], accounts)

    transactions = []
    for i in range(1, transactions_n + 1):
        amount = round(rng.uniform(1, 2500), 2)
        kind = rng.choice(TXN_TYPES)
        transactions.append({
            "transaction_id": f"T{i:09d}",
            "account_id": f"A{rng.randint(1, accounts_n):07d}",
            "transaction_type": kind,
            "amount": f"{amount:.2f}",
            "currency": "USD",
            "status": rng.choice(TXN_STATUSES),
            "merchant_category": rng.choice(["grocery", "dining", "travel", "utilities", "transfer", "other"]),
            "event_timestamp": (base + timedelta(minutes=rng.randrange(0, 525600))).isoformat(),
            "updated_at": (base + timedelta(minutes=rng.randrange(0, 526000))).isoformat(),
        })
    # Deliberate cases: duplicate source event, missing merchant category, unrecognized status.
    if transactions:
        transactions.append(dict(transactions[0]))
        transactions[min(1, len(transactions) - 1)]["merchant_category"] = ""
        transactions[min(2, len(transactions) - 1)]["status"] = "unknown_source_status"
    write_csv(output_dir / "transactions.csv", list(transactions[0]) if transactions else ["transaction_id", "account_id", "transaction_type", "amount", "currency", "status", "merchant_category", "event_timestamp", "updated_at"], transactions)

    print(f"Generated {len(customers)} customers, {len(accounts)} accounts, {len(transactions)} transaction rows in {output_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("data/sample"))
    parser.add_argument("--customers", type=int, default=100)
    parser.add_argument("--accounts", type=int, default=150)
    parser.add_argument("--transactions", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()
    if min(args.customers, args.accounts, args.transactions) < 1:
        parser.error("customers, accounts, and transactions must each be at least 1")
    generate(args.output_dir, args.customers, args.accounts, args.transactions, args.seed)


if __name__ == "__main__":
    main()
