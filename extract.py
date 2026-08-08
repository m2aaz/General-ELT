import os
from config import config
from logger import logger
import exception
import pandas as pd

def extract_csv(filepath=config.filepath):
    try:
        exists = os.path.exists(filepath)
        if exists:
            try:
                df = pd.read_csv(filepath)
                logger.info(f"{config.server}/{config.database}: Successfully extracted {len(df)} rows from {filepath}")
                return df
            except Exception as error:
                logger.exception(f"{config.server}/{config.database}: Failed to read csv: {error}")
                raise exception.DataExtractionError(error)
        else:
            raise FileNotFoundError

    except FileNotFoundError as error:
        logger.exception(f"{config.server}/{config.database}: File does not exist: {error}")
        raise exception.MissingFileError(error)