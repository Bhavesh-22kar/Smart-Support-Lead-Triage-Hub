import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Find project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Get database URL
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in .env file!")
    exit()

# Configure PostgreSQL driver
if DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

try:
    # Create database engine
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 10}
    )

    # Test database connection
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT version();")
        )

        print("\n================================")
        print("Supabase Connected Successfully!")
        print("================================")

        print("\nPostgreSQL Version:")
        print(result.fetchone()[0])

        print("\nDatabase connection is working!")

except Exception as e:
    print("\nDatabase Connection Failed!")
    print("Error:", e)