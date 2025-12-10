# MCP server "GosPlan"
## Развертывание
1. cp .env.example .env
2. docker compose up -d --build

MCP endpoint: http://0.0.0.0:8000/mcp
## Структура
    src/
    ├── mcp_instance.py       # Единственный экземпляр FastMCP
    ├── server.py             # Основная точка входа, инициализация трассировки, запуск сервера
    ├── metrics.py            # Счетчик метрик Prometheus
    ├── tools/                # MCP tools
    │   ├── gosplan_search.py # Поиск по государственным закупкам (223-ФЗ)
    │   ├── gosplan_details.py # Получить подробную информацию о покупке
    │   ├── utils.py          # ToolResult class и функции форматирования
    │   └── models.py         # Pydantic models for validation
    └── utils/
        └── settings.py       # Dynaconf + Pydantic config loader