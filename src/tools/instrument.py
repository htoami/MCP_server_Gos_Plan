"""Описание модуля инструмента."""

import os
from typing import Dict, Any

from fastmcp import Context
from mcp.types import TextContent
from opentelemetry import trace
from pydantic import Field

# Импортируем mcp из единого экземпляра
from mcp_instance import mcp

# Импортируем утилиты
from .utils import ToolResult, _require_env_vars

# OpenTelemetry tracer
tracer = trace.get_tracer(__name__)


@mcp.tool(
    name="tool_name",
    description="""📝 Подробное описание инструмента.

Что делает инструмент, какие проблемы решает, примеры использования.
"""
)
async def tool_name(
        param1: str = Field(
            ...,
            description="Описание параметра 1"
        ),
        param2: int = Field(
            default=10,
            description="Описание параметра 2"
        ),
        ctx: Context = None
) -> ToolResult:
    """
    📝 Подробное описание функции инструмента.

    Args:
        param1: Описание параметра 1
        param2: Описание параметра 2
        ctx: Контекст для логирования и отслеживания прогресса

    Returns:
        ToolResult: Результат выполнения инструмента

    Raises:
        McpError: При ошибках выполнения

    Examples:
        >>> result = await tool_name("value", 10, ctx)
        >>> print(result.content)
    """
    with tracer.start_as_current_span("tool_name") as span:
        # Настройка атрибутов спана
        span.set_attribute("param1", param1)
        span.set_attribute("param2", param2)

        # Логирование начала операции
        await ctx.info("🚀 Начинаем выполнение инструмента")
        await ctx.report_progress(progress=0, total=100)

        try:
            # Основная логика
            result = await perform_operation(param1, param2)

            await ctx.report_progress(progress=100, total=100)
            await ctx.info("✅ Операция завершена успешно")

            span.set_attribute("success", True)

            return ToolResult(
                content=[TextContent(type="text", text=str(result))],
                structured_content={"result": result},
                meta={"operation": "tool_name"}
            )

        except Exception as e:
            span.set_attribute("error", str(e))
            await ctx.error(f"❌ Ошибка выполнения: {e}")
            raise
