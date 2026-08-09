
# Connection Exceptions

class DatabaseConnectionError(Exception):
    pass

class DatabaseQueryError(Exception):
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

###

class MissingDataframe(Exception):
    pass

class FailedWriteOperation(Exception):
    pass

class DuplicateBatchError(Exception):
    pass

class MissingDataError(Exception):
    pass