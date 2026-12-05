from .edit_file import EditFileTool
from .read_file import ReadFileTool
from .shell import ShellTool
from .write_file import WriteFileTool

__all__ = ["EditFileTool", "ReadFileTool", "ShellTool", "WriteFileTool"]


def get_all_builtin_tools() -> list[type]:
    return [ReadFileTool, WriteFileTool, EditFileTool, ShellTool]
