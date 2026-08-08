

class DatabaseConnectionError(Exception):
    pass

class DatabaseQueryError(Exception):
    pass

class MissingFileError(Exception):
    pass

class DataExtractionError(Exception):
    pass

class MissingDataframe(Exception):
    pass

class FailedWriteOperation(Exception):
    pass

class DuplicateBatchError(Exception):
    pass

class MissingDataError(Exception):
    pass