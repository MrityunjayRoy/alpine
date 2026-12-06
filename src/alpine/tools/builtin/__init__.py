from .edit_file import EditFileTool
from .list_dir import ListDirTool
from .read_file import ReadFileTool
from .shell import ShellTool
from .write_file import WriteFileTool

__all__ = ["EditFileTool", "ListDirTool", "ReadFileTool", "ShellTool", "WriteFileTool"]


def get_all_builtin_tools() -> list[type]:
    return [ReadFileTool, WriteFileTool, EditFileTool, ShellTool, ListDirTool]
