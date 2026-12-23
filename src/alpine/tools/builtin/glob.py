from pathlib import Path

from pydantic import BaseModel, Field
import os

from alpine.tools.base_tool import Tool, ToolInvocation, ToolResult, ToolType
from alpine.utils.paths import is_binary_file, resolve_path


class GlobParams(BaseModel):
    pattern: str = Field(..., description="Glob pattern to match")
    path: str = Field(
            ".", description="Directory to search in (default: current directory)"
            )

class GlobTool(Tool):
    name: str = "glob"
    description = "Find files matching a glob pattern. Support ** for recursive matching."
    kind = ToolType.READ
    schema = GlobParams

    async def execute(self, invocation: ToolInvocation) -> ToolResult:
        params = GlobParams(**invocation.params)

        search_path = resolve_path(invocation.cwd, params.path)

        if not search_path.exists():
            return ToolResult.err_result(f"Path searched for doesn't exists: {search_path}")

        try:
            matches = list(search_path.glob(params.pattern))
            matches = [p for p in matches if p.is_file()]
        except Exception as e:
            return ToolResult.err_result(f"Error searching: {e}")

        output_lines: list[str] = []

        for file_path in matches[:1000]:
            try:
                rel_path = file_path.relative_to(invocation.cwd)
            except Exception:
                rel_path = file_path

            output_lines.append(str(rel_path))

        if len(matches) > 1000:
            output_lines.append(f"...limit to 1000 results")


        return ToolResult.success_result(
                "\n".join(output_lines),
                metadata={
                    "path": str (search_path),
                    "matches": len(matches),
                    }
                )

    def _find_files(self, search_path: Path) -> list[Path]:
        files: list[Path] = []

        for root, dirs, filenames in os.walk(search_path):
            dirs[:] = [
                    d for d in dirs if d not in {"node_modules", "__pycache__", ".git", ".env", "venv"}
                    ]

            for filename in filenames:
                if filename.startswith("."):
                    continue

                file_path = Path(root) / filename
                if not is_binary_file(file_path):
                    files.append(file_path)
                    if len(files) >= 500:
                        return files

        return files
