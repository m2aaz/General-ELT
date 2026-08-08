
from dataclasses import dataclass
from datetime import date

@dataclass
class Config:
    server: str
    database: str
    driver: str
    filepath: str
    raw_db_name: str
    etl_db_name : str
    trusted_connection: bool = True


config = Config(
    server=r"DEVICE/TESTSERV",
    database="superstore_db",
    driver="ODBC Driver 17 for SQL Server",
    filepath="raw_data/raw_superstore.csv",
    raw_db_name="raw_superstore",
    etl_db_name="etl_batches"
)