import os
from config import config
from logger import extract_logger as logger
from exception import InvalidFileFormatError, DataExtractionError, MissingFileError, MissingColumnError
import pandas as pd

def existence_check(filepath, config):
    if (os.path.exists(filepath)):
        logger.info(f"{config.server}/{config.database}: Existence Check Passed. {filepath} Exists.")
    else:
        logger.error(f"{config.server}/{config.database}: File does not exist.")
        raise MissingFileError

def validate_type(filepath, config):
    name, extension = os.path.splitext(filepath)
    if extension in config.supported_file_types:
        logger.info(f"{config.server}/{config.database}: Type Check Passed. File Exists: {filepath}.")
    else:
        logger.error(f"{config.server}/{config.database}: Validation Failed, Invalid File Format: {extension}.")
        raise InvalidFileFormatError

def validate_data(df, filepath, config):
    if df.empty:
        logger.error(f"{config.server}/{config.database}: Extracted Data is Empty: {filepath}")
        raise DataExtractionError("Empty File.")
    else:
        missing_cols = []
        for col in config.expected_columns:
            if col not in df.columns:
                missing_cols.append(col)
        if missing_cols:
            logger.error(f"{config.server}/{config.database}: Missing Columns: {missing_cols}")
            raise MissingColumnError
        logger.info(f"{config.server}/{config.database}: No Missing Columns in {filepath}")

READTYPE = {
    ".csv": pd.read_csv,
    ".xlsx": pd.read_excel,
    ".json": pd.read_json,
    ".parquet": pd.read_parquet
}

def read_df(filepath, config):
    try:
        extension = os.path.splitext(filepath)[1].lower()
        df = READTYPE[extension](filepath)
        logger.info(f"{config.server}/{config.database}: File [{filepath}] Read Successfully.")
        validate_data(df, filepath, config)
        return df
    except Exception as error:
        logger.exception(f"{config.server}/{config.database}: Failed Data Extraction.")
        raise DataExtractionError from error

def extract(filepath=config.raw_data_path, config=config):
    existence_check(filepath, config)
    validate_type(filepath, config)
    return read_df(filepath, config)

def main():
    eval = extract()
main()