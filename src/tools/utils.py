"""Утилиты для MCP инструментов."""

import json
import os
from dataclasses import dataclass
from typing import Any

from mcp.shared.exceptions import ErrorData, McpError
from mcp.types import TextContent


@dataclass
class ToolResult:
    """Унифицированная структура результата для MCP инструментов."""

    content: list[TextContent]  # Человеко-читаемый текст для LLM
    structured_content: (
        dict[str, Any] | list[dict[str, Any]]
    )  # Сырые данные API
    meta: dict[str, Any]  # Метаданные выполнения (параметры, счётчики)


def _require_env_vars(vars: list[str]) -> dict[str, str]:
    """
    Проверка и получение переменных окружения.

    Args:
        vars: Список имён переменных окружения

    Returns:
        Словарь переменных окружения

    Raises:
        McpError: Если какая-либо переменная отсутствует
    """
    missing = [v for v in vars if not os.getenv(v)]
    if missing:
        raise McpError(
            ErrorData(
                code=-32603,
                message=f"Missing environment variables: {', '.join(missing)}",
            )
        )
    return {v: os.getenv(v) for v in vars}  # type: ignore


def format_api_error(text: str, code: int) -> str:
    """
    Форматирование ошибки API для отображения пользователю.

    Args:
        text: Текст ответа API
        code: HTTP код ответа

    Returns:
        Отформатированное сообщение об ошибке
    """
    if code == 404:
        return "Документ не найден"
    elif code == 422:
        # Парсинг ошибок валидации Pydantic
        try:
            error_data = json.loads(text)
            detail = error_data.get("detail", [])
            if isinstance(detail, list):
                messages = []
                for err in detail:
                    loc = ".".join(str(x) for x in err.get("loc", []))
                    msg = err.get("msg", "Unknown error")
                    messages.append(f"{loc}: {msg}")
                return "Ошибки валидации:\n  - " + "\n  - ".join(messages)
        except Exception:
            pass
    return f"HTTP {code}: {text[:200]}"


def format_purchase_summary(purchase: dict[str, Any]) -> str:
    """
    Форматирование краткой информации о закупке.

    Args:
        purchase: Словарь с данными закупки

    Returns:
        Отформатированный текст
    """
    stage_map = {
        1: "Подача заявок",
        2: "Работа комиссии",
        3: "Закупка завершена",
        4: "Закупка отменена",
    }

    okpd2_codes = ", ".join(purchase.get("okpd2") or [])
    close_at = purchase.get("submission_close_at")
    close_at_str = close_at if close_at else "не указано"

    max_price = purchase.get("max_price", 0)
    max_price_str = f"{max_price:,.2f}" if max_price else "не указано"

    return f"""---
Номер закупки: {purchase['purchase_number']}
Заказчик (ИНН): {purchase['customer']}
Предмет: {purchase['object_info']}
Максимальная цена: {max_price_str} {purchase['currency_code']}
Окончание подачи заявок: {close_at_str}
Этап: {stage_map.get(purchase['stage'], 'неизвестно')}
Регион: {purchase['region']}
ОКПД2: {okpd2_codes or 'не указано'}
---"""


def format_purchase_list(purchases: list[dict[str, Any]], total: int) -> str:
    """
    Форматирование списка закупок.

    Args:
        purchases: Список закупок
        total: Общее количество найденных закупок

    Returns:
        Отформатированный текст
    """
    header = f"Найдено закупок: {total}\nПоказано: {len(purchases)}\n\n"
    summaries = [format_purchase_summary(p) for p in purchases]
    return header + "\n\n".join(summaries)


def format_purchase_details(purchase: dict[str, Any]) -> str:
    """
    Форматирование детальной информации о закупке с документами.

    Args:
        purchase: Словарь с данными закупки

    Returns:
        Отформатированный текст
    """
    text = format_purchase_summary(purchase)

    # Добавляем места поставки
    if purchase.get("delivery_places"):
        text += "\n\nМеста поставки:\n"
        for place in purchase["delivery_places"]:
            text += f"  - {place}\n"

    # Добавляем документы
    docs = purchase.get("docs", [])
    text += f"\n\nДокументы закупки ({len(docs)}):\n"
    for doc in docs:
        text += f"  - {doc['doc_type']} (опубликовано: {doc['published_at']})\n"

    # Добавляем связанные планы
    if purchase.get("plan_numbers"):
        text += (
            f"\n\nСвязанные планы закупок: {', '.join(purchase['plan_numbers'])}\n"
        )

    return text
