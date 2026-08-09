import os
from config import config
from logger import logger
from exception import InvalidFileFormatError, DataExtractionError, MissingFileError
import pandas as pd

def existence_check(filepath, config):
    if (os.path.exists(filepath)):
        logger.info(f"{config.server}/{config.database}: Existence Check Passed. Valid Extension.")
        return True
    else:
        logger.error(f"{config.server}/{config.database}: File does not exist.")
        raise MissingFileError

def validate_type(filepath, config):
    name, extension = os.path.splitext(filepath)
    if extension in config.supported_file_types:
        logger.info(f"{config.server}/{config.database}: Type Check Passed. File Exists: {filepath}.")
        return True
    else:
        logger.error(f"{config.server}/{config.database}: Validation Failed, Invalid File Type.")
        raise InvalidFileFormatError

READTYPE = {
    ".csv": pd.read_csv,
    ".xlsx": pd.read_excel,
    ".json": pd.read_json,
    ".parquet": pd.read_parquet
}

def read_df(filepath):
    try:
        extension = os.path.splitext(filepath)[1].lower()
        if extension not in READTYPE:
            logger.error(f"{config.server}/{config.database}: Unsupported File Format: {extension}")
            raise InvalidFileFormatError
        
        df = READTYPE[extension](filepath)
        logger.info(f"{config.server}/{config.database}: File [{filepath}] Read Successfully.")
        return df
    except Exception as error:
        logger.exception(f"{config.server}/{config.database}: Failed Data Extraction.")
        raise DataExtractionError from error

def extract(filepath=config.raw_data_path, config=config):
    existence_check(filepath, config)
    validate_type(filepath, config)
    return read_df(filepath)

def main():
    eval = extract()
main()