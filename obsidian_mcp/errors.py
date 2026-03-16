from enum import StrEnum


class ErrorCode(StrEnum):
    NOTE_NOT_FOUND = "NOTE_NOT_FOUND"
    NOTE_EXISTS = "NOTE_EXISTS"
    INVALID_PATH = "INVALID_PATH"
    EMPTY_CONTENT = "EMPTY_CONTENT"
    YAML_ERROR = "YAML_ERROR"
    IO_ERROR = "IO_ERROR"


class ObsidianError(Exception):
    def __init__(self, code: ErrorCode, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)
