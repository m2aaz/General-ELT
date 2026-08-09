
import pandas as pd
from config import config
from logger import load_logger as logger
from exception import LoadWriteOpError, FailedTableCreationError, LoadAppendError
from sqlalchemy import inspect

class Load:
    def __init__(self, data, engine):
        self.data = pd.DataFrame(data) # NOTE TO SELF: Remove pd.DataFrame 
        self.engine = engine

    def table_exists(self):
        inspector = inspect(self.engine)
        table_exists = inspector.has_table(config.raw_table_name)
        logger.info(f"{config.server}/{config.database}: Table Existence Check: {table_exists}")
        return table_exists

    def create_table(self):
        try:
            self.data.to_sql(config.raw_table_name, self.engine, if_exists="fail", index=False)
            logger.info(f"{config.server}/{config.database}: Created New Table: {config.raw_table_name}")
        except Exception as error:
            logger.error(f"{config.server}/{config.database}: Failed to Create Table: {config.raw_table_name}")
            raise FailedTableCreationError("Table Creation Failure") from error

    def append(self):
        try:
            self.data.to_sql(config.raw_table_name, self.engine, if_exists="append", index=False)
        except Exception as error:
            logger.error(f"{config.server}/{config.database}: Failed to Ingest Data {error}")
            raise LoadAppendError("Invalid Data Ingestion") from error

    def write(self):
        if not self.table_exists():
            self.create_table()
        else:
            self.append()


def main():

    pass

main()