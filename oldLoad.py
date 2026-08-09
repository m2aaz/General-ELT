from connections import Database
from extract import extract_csv
import pandas as pd
import exception
from config import config
from sqlalchemy import exc, inspect, text
from logger import logger
from datetime import datetime
import uuid
import hashlib


def calculate_file_hash(filepath):
    sha = hashlib.sha256()
    with open(filepath, "rb") as file:
        while chunk := file.read(8192):
            sha.update(chunk)
    return sha.hexdigest()

def table_exists(engine, table_name):
    inspector = inspect(engine)
    return inspector.has_table(table_name)

def write_to_sql(data, engine, db_name):
    data.to_sql(db_name, engine, if_exists='append', index=False)
    logger.info(msg=f"{config.server}/{config.database}: Created/Appended {db_name}")


class Metadata:
    def __init__(self, engine):
        self.db_name = config.etl_db_name
        self.engine = engine
        self.batch_id = str(uuid.uuid4())
        self.file_hash = calculate_file_hash(config.filepath)
        logger.info(f"{config.server}/{config.database}: Initialized metadata tracker with batch_id: {self.batch_id}")
        self.create_metadata_table()


    def create_metadata_table(self):
        if not table_exists(self.engine, self.db_name):
            logger.info(f"{config.server}/{config.database}: Creating metadata table: {self.db_name}")

            create_sql = f"""
            CREATE TABLE {self.db_name} (
                batch_id NVARCHAR(36) PRIMARY KEY,
                source_file NVARCHAR(500),
                file_hash NVARCHAR(64),
                loaded_at DATETIME,
                row_count INT,
                status NVARCHAR(50)
            )
            """

            with self.engine.connect() as newConnect:
                newConnect.execute(text(create_sql))
                newConnect.commit()
            logger.info(f"{config.server}/{config.database}: Created {self.db_name}")
        else:
            logger.info(f"{config.server}/{config.database}: Metadata table already exists: {self.db_name}")


    def log_batch(self, row_count, status):
        metadata_df = pd.DataFrame([{
            "batch_id": self.batch_id,
            "source_file": config.filepath,
            "file_hash": self.file_hash,
            "loaded_at": datetime.now(),
            "row_count": row_count,
            "status": status

        }])

        try:
            metadata_df.to_sql(self.db_name, self.engine, if_exists='append', index=False)
            logger.info(f"{config.server}/{config.database}: Logged batch {self.batch_id} with status: {status}")

        except Exception as error:
            logger.exception(f"{config.server}/{config.database}: Failed to log metadata: {error}")
            raise exception.FailedWriteOperation(error)

    def batch_exists(self):
        query = text(f"""
            SELECT COUNT(*)
            FROM {self.db_name}
            WHERE file_hash = :file_hash
            AND status = 'Success'
        """)

        with self.engine.connect() as newConnect:
            count = newConnect.execute(query, {"file_hash": self.file_hash}).scalar()
        return count > 0



class Load:
    def __init__(self, engine):
        self.engine = engine
        self.data = None
        self.metadata = Metadata(engine)
        self.extract()

    def extract(self):
        try:
            logger.info(f"{config.server}/{config.database}: Extracting data from {config.filepath}")
            self.data = extract_csv()

            if self.data is None or self.data.empty:
                raise exception.MissingDataError("Extracted data is empty")
            logger.info(f"{config.server}/{config.database}: Successfully extracted {len(self.data)} rows from {config.filepath}")

        except Exception as error:
            logger.exception(f"{config.server}/{config.database}: Failed to extract CSV: {error}")
            raise exception.MissingDataError(error)

    def write(self, table_name, if_exists='replace'):
        if self.data is None or self.data.empty:
            raise exception.MissingDataError("No data to write")
        
        try:
            if self.metadata.batch_exists():
                logger.info(f"{config.server}/{config.database}: ERROR: Trying to insert duplicate batch")
                self.metadata.log_batch(len(self.data), 'Duplicate')
                raise exception.DuplicateBatchError("This file has already been loaded.")
            
            logger.info(f"{config.server}/{config.database}: Writing {len(self.data)} rows to {table_name}...")
            
            if if_exists not in ['fail', 'replace', 'append']:
                raise ValueError(f"Invalid if_exists value: {if_exists}")
            
            self.data.to_sql(table_name, self.engine, if_exists=if_exists, index=False)
            
            row_count = len(self.data)
            logger.info(f"{config.server}/{config.database}: Successfully wrote {row_count} rows to {table_name}")
            self.metadata.log_batch(row_count, 'Success')
        
        except exception.DuplicateBatchError:
            raise
        
        except exc.SQLAlchemyError as error:
            logger.exception(f"{config.server}/{config.database}: Database write failed: {error}")
            self.metadata.log_batch(len(self.data), 'Failed')
            raise exception.FailedWriteOperation(error)
        
        except Exception as error:
            logger.exception(f"{config.server}/{config.database}: Unexpected error during write: {error}")
            self.metadata.log_batch(len(self.data), 'Failed')
            raise exception.FailedWriteOperation(error)
    def get_data(self):
        if self.data is None:
            raise exception.MissingDataError("No data loaded")
        return self.data

    def get_metadata(self, data, status):
        metadata = pd.DataFrame([{
            "batch_id": uuid.uuid4(),
            "source_file": config.filepath,
            "file_hash": self.metadata.file_hash,
            "loaded_at": datetime.now(),
            "row_count": len(data),
            "status": status
        }])
        return metadata



def main():
    newDB = Database()
    newDB.connect()
    newEngine = newDB.return_engine()
    newLoad = Load(newEngine)
    newLoad.write("raw_superstore", if_exists="append")
    newDB.disconnect()

if __name__ == "__main__":
    main()