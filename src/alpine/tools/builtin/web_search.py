from pydantic import BaseModel, Field
from ddgs import DDGS
from alpine.tools.base_tool import Tool, ToolResult, ToolInvocation, ToolType

class WebSearchParams(BaseModel):
    query: str = Field(..., description="Search query")
    max_results: int = Field(
            10,
            ge=1,
            le=20,
            description="Maximum results to return( default: 10 )"
            )


class WebSearchTool(Tool):
    name: str = "web_search"
    description: str = "Search the web for information. Return search results with titles, URLs and snippet"
    kind: ToolType = ToolType.NETWORK
    schema = WebSearchParams

    async def execute(self, invocation: ToolInvocation) -> ToolResult:
        params = WebSearchParams(**invocation.params)

        try:
            results = DDGS().text(
                    params.query,
                    region="us-en",
                    safesearch="off",
                    timelimit="y",
                    page=1,
                    backend="auto"
                    )
        except Exception as e:
            return ToolResult.err_result( f"Search Failed: {e}")

        if not results:
            return ToolResult.success_result(
                    f"No results were found for: {params.query}",
                    metadata={
                        "results": 0,
                        }
                    )

        output_lines = [f"Search results for: {params.query}"]


        for i, result in enumerate(results, start=1):
            output_lines.append(f"{i}. Title: {result['title']}")
            output_lines.append(f"   URL: {result['href']}")
            if result.get("body"):
                output_lines.append(f"   Snippet: {result['body']}")

            output_lines.append("")

        return ToolResult.success_result(
                "\n".join(output_lines),
                metadata={
                    "results": len(results)
                    }
                )

