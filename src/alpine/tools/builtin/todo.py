from typing import Literal

from pydantic import BaseModel, Field

from alpine.config.config import Config
from alpine.tools.base_tool import Tool, ToolInvocation, ToolResult, ToolType


class TodoParams(BaseModel):
    action: Literal["add", "list", "complete", "remove", "clear"] = Field(
        ...,
        description="Action to perform on the todo list: add, list, complete, remove, or clear",
    )
    content: str | None = Field(
        None,
        description="Task description (required for 'add' action)",
    )
    id: int | None = Field(
        None,
        description="Task ID (required for 'complete' and 'remove' actions)",
    )


class TodoTool(Tool):
    name = "todo"
    description = "Manage a todo list for tracking tasks during the session (add, list, complete, remove, clear)."
    kind = ToolType.MEMORY
    schema = TodoParams

    def __init__(self, config: Config) -> None:
        super().__init__(config)
        self._todos: list[dict[str, object]] = []
        self._next_id: int = 1

    async def execute(self, invocation: ToolInvocation) -> ToolResult:
        params = TodoParams(**invocation.params)

        if params.action == "add":
            if not params.content or not params.content.strip():
                return ToolResult.err_result("'content' is required for 'add' action.")
            todo = {
                "id": self._next_id,
                "content": params.content.strip(),
                "completed": False,
            }
            self._todos.append(todo)
            self._next_id += 1
            return ToolResult.success_result(
                f"Added todo #{todo['id']}: {todo['content']}",
                metadata={"todo": todo, "count": len(self._todos)},
            )

        if params.action == "list":
            if not self._todos:
                return ToolResult.success_result(
                    "Todo list is empty.",
                    metadata={"count": 0},
                )
            lines = []
            for item in self._todos:
                status = "x" if item["completed"] else " "
                lines.append(f"[{status}] #{item['id']}: {item['content']}")
            return ToolResult.success_result(
                "\n".join(lines),
                metadata={"count": len(self._todos)},
            )

        if params.action == "complete":
            if params.id is None:
                return ToolResult.err_result("'id' is required for 'complete' action.")
            for item in self._todos:
                if item["id"] == params.id:
                    item["completed"] = True
                    return ToolResult.success_result(
                        f"Completed todo #{item['id']}: {item['content']}",
                        metadata={"todo": item},
                    )
            return ToolResult.err_result(f"Todo #{params.id} not found.")

        if params.action == "remove":
            if params.id is None:
                return ToolResult.err_result("'id' is required for 'remove' action.")
            for idx, item in enumerate(self._todos):
                if item["id"] == params.id:
                    removed = self._todos.pop(idx)
                    return ToolResult.success_result(
                        f"Removed todo #{removed['id']}: {removed['content']}",
                        metadata={"todo": removed, "count": len(self._todos)},
                    )
            return ToolResult.err_result(f"Todo #{params.id} not found.")

        if params.action == "clear":
            count = len(self._todos)
            self._todos.clear()
            return ToolResult.success_result(
                f"Cleared {count} todo(s).",
                metadata={"cleared": count},
            )

        return ToolResult.err_result(f"Unknown action: {params.action}")
