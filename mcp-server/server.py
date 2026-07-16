"""Atlas MCP Server — exposes backend capabilities as MCP tools.

Tools proxy to the FastAPI backend via HTTP REST, allowing external
AI agents (Cursor, Claude Desktop, etc.) to access company knowledge,
analytics data, and web search through the Model Context Protocol.
"""

import json
import os

import httpx
from mcp.server.fastmcp import FastMCP

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

mcp = FastMCP(
    "Atlas MCP Server",
    instructions=(
        "Atlas Enterprise AI assistant tools. Use search_knowledge for "
        "internal SOP/docs, get_analytics_summary for company data, "
        "get_department_employees for team info, and web_search for external info."
    ),
)


async def _get(path: str) -> dict | list:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(f"{BACKEND_URL}{path}")
        response.raise_for_status()
        return response.json()


async def _post(path: str, payload: dict) -> dict | list:
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(f"{BACKEND_URL}{path}", json=payload)
        response.raise_for_status()
        return response.json()


@mcp.tool()
async def search_knowledge(query: str) -> str:
    """Search internal company knowledge base (SOP, docs, guidelines).

    Args:
        query: Natural language search query about company policies or documentation.
    """
    data = await _post("/knowledge/search", {"query": query})
    results = data.get("results", [])
    if not results:
        return "No relevant documents found in the knowledge base."

    parts = []
    for i, item in enumerate(results, 1):
        parts.append(
            f"[{i}] Source: {item['source']}\n{item['content']}"
        )
    return "\n\n---\n\n".join(parts)


@mcp.tool()
async def get_analytics_summary() -> str:
    """Get company analytics summary: employees, departments, budgets, salaries."""
    data = await _get("/analytics/summary")
    lines = [
        "Company Analytics Summary:",
        f"- Total employees: {data['total_employees']}",
        f"- Total departments: {data['total_departments']}",
        f"- Total budget: ${data['total_budget']:,.2f}",
        f"- Average salary: ${data['avg_salary']:,.2f}",
        "",
        "Departments:",
    ]
    for dept in data.get("departments", []):
        lines.append(
            f"- {dept['name']}: {dept['headcount']} employees, "
            f"budget ${dept['budget']:,.2f}, avg salary ${dept['avg_salary']:,.2f}"
        )
    return "\n".join(lines)


@mcp.tool()
async def get_department_employees(department: str) -> str:
    """List employees in a specific department.

    Args:
        department: Department name, e.g. Engineering, Marketing, Sales, HR, Finance.
    """
    data = await _get(f"/analytics/departments/{department}/employees")
    if not data:
        return f"No employees found in department: {department}"

    lines = [f"Employees in {department}:"]
    for emp in data:
        lines.append(
            f"- {emp['name']} ({emp['position']}), "
            f"salary ${emp['salary']:,.2f}, hired {emp.get('hire_date', 'N/A')}"
        )
    return "\n".join(lines)


@mcp.tool()
async def web_search(query: str) -> str:
    """Search the web for external information when internal knowledge is insufficient.

    Args:
        query: Search query for external web sources.
    """
    try:
        data = await _post("/search/", {"query": query})
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            return "No web search results found."
        raise

    results = data.get("results", [])
    if not results:
        return "No web search results found."

    parts = []
    for i, item in enumerate(results, 1):
        parts.append(
            f"[{i}] {item['title']}\n{item['body']}\nSource: {item['href']}"
        )
    return "\n\n".join(parts)


@mcp.tool()
async def get_sales_quarter(quarter: str, year: int) -> str:
    """Get sales/revenue data for a specific quarter and year.

    Args:
        quarter: Quarter identifier, e.g. Q1, Q2, Q3, Q4.
        year: Year, e.g. 2026.
    """
    data = await _get(f"/analytics/sales/{quarter.upper()}/{year}")
    lines = [
        f"Sales {data['quarter']} {data['year']}: Rp {data['total_amount']:,.0f}",
        "",
        "By region:",
    ]
    for r in data.get("regions", []):
        lines.append(f"- {r['region']}: Rp {r['total_amount']:,.0f}")
    return "\n".join(lines)


@mcp.tool()
async def health_check() -> str:
    """Check if the Atlas backend API is healthy and reachable."""
    data = await _get("/health")
    return json.dumps(data, indent=2)


if __name__ == "__main__":
    mcp.run(transport="stdio")
