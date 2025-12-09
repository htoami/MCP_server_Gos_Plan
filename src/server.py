"""MCP сервер для [описание сервера]."""

# Standard library
import os
from typing import Dict, Any

# Third-party
from dotenv import load_dotenv, find_dotenv

# Load environment variables
load_dotenv(find_dotenv())

from fastmcp import FastMCP, Context
from opentelemetry import trace

# Импортируем единый экземпляр FastMCP
from mcp_instance import mcp

# Константы
PORT = int(os.getenv("PORT", "8000"))

# OpenTelemetry tracer
tracer = trace.get_tracer(__name__)


# Инициализация трейсинга
def init_tracing():
    """Инициализация OpenTelemetry для трейсинга."""
    # ... код инициализации


init_tracing()

# Импортируем инструменты
from tools.tool_name import tool_name


# Добавляем промпты (опционально)
@mcp.prompt()
def my_prompt(query: str = "") -> str:
    """Описание промпта."""
    return f"Промпт для: {query}"


def main():
    """Запуск MCP сервера с HTTP транспортом."""
    print("=" * 60)
    print("🌐 ЗАПУСК MCP СЕРВЕРА")
    print("=" * 60)
    print(f"🚀 MCP Server: http://0.0.0.0:{PORT}/mcp")
    print("=" * 60)

    # Запускаем MCP сервер с streamable-http транспортом
    mcp.run(
        transport="streamable-http",
        host="0.0.0.0",
        port=PORT,
        stateless_http=True,
    )


if __name__ == "__main__":
    main()
