
# Connection Exceptions

class ConnectError(Exception):
    pass

class DatabaseConnectionError(ConnectError):
    pass

class DatabaseQueryError(ConnectError):
    pass

# Extraction Exceptions

class ExtractionError(Exception):
    pass

class MissingFileError(ExtractionError):
    pass

class DataExtractionError(ExtractionError):
    pass

class InvalidFileFormatError(ExtractionError):
    pass

class MissingColumnError(ExtractionError):
    pass

# - - - - - #

class MissingDataframe(Exception):
    pass

class FailedWriteOperation(Exception):
    pass

class DuplicateBatchError(Exception):
    pass

class MissingDataError(Exception):
    pass