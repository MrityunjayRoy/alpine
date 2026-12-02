from .edit_file import EditFileTool
from .read_file import ReadFileTool
from .write_file import WriteFileTool

__all__ = ["ReadFileTool"]


def get_all_builtin_tools() -> list[type]:
    return [
        ReadFileTool,
        WriteFileTool,
        EditFileTool,
    ]
