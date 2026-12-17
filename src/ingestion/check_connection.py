import os
import sys

import psycopg
from dotenv import load_dotenv


def main() -> None:
    load_dotenv()

    try:
        with psycopg.connect(
            host=os.environ["POSTGRES_HOST"],
            port=os.environ["POSTGRES_PORT"],
            dbname=os.environ["POSTGRES_DB"],
            user=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            connect_timeout=5,
        ) as conn:
            version = conn.execute("SELECT version()").fetchone()
    except psycopg.OperationalError as exc:
        print(f"Could not connect: {exc}")
        sys.exit(1)

    print(f"Connection OK - {version[0]}")


if __name__ == "__main__":
    main()
