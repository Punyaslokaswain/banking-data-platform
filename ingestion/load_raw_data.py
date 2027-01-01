from getpass import getpass
import hashlib
import os
from pathlib import Path

import snowflake.connector


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "sample"

FILES = {
    "customers": (
        "CUSTOMERS",
        [
            "CUSTOMER_ID", "FIRST_NAME", "LAST_NAME", "EMAIL",
            "CUSTOMER_STATUS", "CREATED_AT", "UPDATED_AT",
        ],
    ),
    "accounts": (
        "ACCOUNTS",
        [
            "ACCOUNT_ID", "CUSTOMER_ID", "ACCOUNT_TYPE",
            "ACCOUNT_STATUS", "OPENED_AT", "CURRENCY",
        ],
    ),
    "transactions": (
        "TRANSACTIONS",
        [
            "TRANSACTION_ID", "ACCOUNT_ID", "TRANSACTION_TYPE",
            "AMOUNT", "CURRENCY", "STATUS", "MERCHANT_CATEGORY",
            "EVENT_TIMESTAMP", "UPDATED_AT",
        ],
    ),
}

STAGE = "BANKING_DB.RAW.BANKING_STAGE"
FILE_FORMAT = "BANKING_DB.RAW.BANKING_CSV_FORMAT"


def connect():
    settings = {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
        "database": "BANKING_DB",
        "schema": "RAW",
    }

    role = os.getenv("SNOWFLAKE_ROLE")
    if role:
        settings["role"] = role

    password = os.getenv("SNOWFLAKE_PASSWORD") or getpass("Snowflake password: ")
    settings["password"] = password

    return snowflake.connector.connect(**settings)


def load_file(cursor, file_key, table, columns):
    path = DATA_DIR / f"{file_key}.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    stage_folder = f"{file_key}/{digest}"
    file_uri = ("file://" + path.as_posix()).replace("'", "''")

    print(f"Uploading {path.name} ...")
    cursor.execute(
        f"PUT '{file_uri}' @{STAGE}/{stage_folder} "
        "AUTO_COMPRESS=FALSE OVERWRITE=FALSE"
    )
    print("PUT result:", cursor.fetchall())

    target_columns = ", ".join(columns)
    source_columns = ", ".join(
        f"${number}" for number in range(1, len(columns) + 1)
    )

    print(f"Copying into RAW.{table} ...")
    cursor.execute(
        f"""
        COPY INTO BANKING_DB.RAW.{table} ({target_columns})
        FROM (
            SELECT {source_columns}
            FROM @{STAGE}/{stage_folder}
        )
        FILE_FORMAT = (FORMAT_NAME = '{FILE_FORMAT}')
        ON_ERROR = 'ABORT_STATEMENT'
        """
    )
    print("COPY result:", cursor.fetchall())


def main():
    print(f"Looking for CSV files in: {DATA_DIR}")
    connection = connect()
    try:
        with connection.cursor() as cursor:
            for file_key, (table, columns) in FILES.items():
                load_file(cursor, file_key, table, columns)
    finally:
        connection.close()


if __name__ == "__main__":
    main()