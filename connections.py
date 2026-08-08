
from config import config
from sqlalchemy import create_engine, exc
import exception
from logger import logger

class Database:
    def __init__(self, config=config):
        self.config = config

    def connect(self):
        logger.info(msg=f"{config.server}/{config.database}: Constructing Database Engine")
        if (config.trusted_connection): trust = 'yes' 
        else: trust = 'false'
        connect_string = f'mssql+pyodbc://{config.server}/{config.database}?driver={config.driver}&trusted_connection={trust}'
        self.engine = create_engine(connect_string)
        try:
            self.engine.connect()
        except exc.OperationalError as error:
            logger.exception(f"{config.server}/{config.database}: Failed to connect to engine: {error}")
            raise exception.DatabaseConnectionError(error)


    def disconnect(self):
        try:
            self.engine.dispose()
            logger.info(msg=f"{config.server}/{config.database}: Database Engine Disposed")
        except Exception as error:
            logger.exception(f"{config.server}/{config.database}: Failed to dispose engine: {error}")

    def execute(self, cmd):
        try:
            with self.engine.begin() as connection:
                connection.execute(cmd)
        except exc.SQLAlchemyError as error:
            logger.exception(f"{config.server}/{config.database}: Query execution failed: {error}")
            raise exception.DatabaseQueryError(error)

    def fetch(self, cmd):
        try:
            with self.engine.begin() as connection:
                result = connection.execute(cmd)
                return result.fetchall()
        except exc.SQLAlchemyError as error:
            logger.exception(f"{config.server}/{config.database}: Query execution failed: {error}")
            raise exception.DatabaseQueryError(error)

    def transaction_handling(self):
        pass

    def return_engine(self):
        return self.engine

def main():
    newDB = Database()
    newDB.connect()
    newDB.disconnect()
    main()