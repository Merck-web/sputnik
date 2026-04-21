class FileNotFoundError(Exception):
    def __init__(self, file_id: str) -> None:
        self.file_id = file_id
        super().__init__(f"File not found: {file_id}")


class StoredFileNotFoundError(Exception):
    def __init__(self, file_id: str) -> None:
        self.file_id = file_id
        super().__init__(f"Stored file not found on disk: {file_id}")


class FileTooLargeError(Exception):
    def __init__(self, size: int, max_size: int) -> None:
        self.size = size
        self.max_size = max_size
        super().__init__(f"File size {size} exceeds limit {max_size}")


class UnsupportedMimeTypeError(Exception):
    def __init__(self, mime_type: str) -> None:
        self.mime_type = mime_type
        super().__init__(f"Unsupported MIME type: {mime_type}")


class EmptyFileError(Exception):
    pass
