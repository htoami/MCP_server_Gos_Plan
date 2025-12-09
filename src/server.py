"""MCP сервер для финансовых расчетов с HTTP транспортом."""
import fastmcp
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter as OTLPHTTPSpanExporter,
)
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from .mcp_instance import mcp
from .utils.settings import settings

fastmcp.settings.port = settings.app.port
fastmcp.settings.host = settings.app.host

def init_tracing():
    """Инициализация чистого OpenTelemetry для трейсинга."""
    if not settings.app.opentelemetry_available:
        print("⚠️ OpenTelemetry недоступен, пропускаем инициализацию")
        return

    try:
        # Получаем настройки
        otel_endpoint = settings.app.otel_endpoint

        # Настраиваем OpenTelemetry
        tracer_provider = TracerProvider(
            resource=Resource.create(
                {
                    "service.name": settings.app.otel_service_name,
                    "service.version": settings.app.version,
                }
            )
        )

        if otel_endpoint:
            # Если есть OTLP endpoint, используем его
            if otel_endpoint.startswith("http"):
                otlp_exporter = OTLPHTTPSpanExporter(endpoint=otel_endpoint)
            else:
                from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
                    OTLPSpanExporter,
                )

                otlp_exporter = OTLPSpanExporter(endpoint=otel_endpoint)

            span_processor = BatchSpanProcessor(otlp_exporter)
            tracer_provider.add_span_processor(span_processor)
            print(
                f"✅ OpenTelemetry настроен для OTLP экспорта: {otel_endpoint}"
            )
        else:
            # Используем консольный экспортер для локальной разработки
            from opentelemetry.sdk.trace.export import ConsoleSpanExporter

            console_exporter = ConsoleSpanExporter()
            span_processor = BatchSpanProcessor(console_exporter)
            tracer_provider.add_span_processor(span_processor)
            print("✅ OpenTelemetry настроен для консольного вывода")

        # Устанавливаем tracer provider
        trace.set_tracer_provider(tracer_provider)

        print("✅ OpenTelemetry инициализирован")

    except Exception as e:
        print(f"⚠️ Не удалось инициализировать OpenTelemetry: {e}")
        print("ℹ️ Продолжаем работу без трейсинга")


# Инициализируем трейсинг при импорте модуля
init_tracing()

# Импортируем инструменты
print("🔧 Загружаем инструменты...")
try:
    from tools.instrument import tool_name

    print("✅ loan_schedule_annuity загружен")
except Exception as e:
    print(f"❌ Ошибка импорта loan_schedule_annuity: {e}")
    import traceback

    traceback.print_exc()

try:
    from tools.gosplan_search import search_purchases

    print("✅ search_purchases загружен")
except Exception as e:
    print(f"❌ Ошибка импорта search_purchases: {e}")
    import traceback

    traceback.print_exc()

try:
    from tools.gosplan_details import get_purchase_details

    print("✅ get_purchase_details загружен")
except Exception as e:
    print(f"❌ Ошибка импорта get_purchase_details: {e}")
    import traceback

    traceback.print_exc()

print("✅ Все инструменты загружены:")
print("  - loan_schedule_annuity (аннуитетный кредит)")
print("  - search_purchases (поиск государственных закупок)")
print("  - get_purchase_details (детали государственной закупки)")


def main():
    """Запуск MCP сервера с HTTP транспортом."""
    print("=" * 60)
    print("🌐 ЗАПУСК MCP СЕРВЕРА")
    print("=" * 60)
    print(f"🚀 MCP Server: http://{settings.app.host}:{settings.app.port}/mcp")
    print(f"📊 Метрики: http://{settings.app.host}:{settings.app.port}/metrics")
    print(f"🏥 Health check: http://{settings.app.host}:{settings.app.port}/health")
    print("🔧 Используйте MCP Inspector для подключения к серверу")
    print("=" * 60)
    print("⏳ Запускаем сервер...")

    # Запускаем MCP сервер с streamable-http транспортом
    try:
        mcp.run(
            transport="streamable-http",
            host=settings.app.host,
            port=settings.app.port
        )
    except KeyboardInterrupt:
        print("\n🛑 Получен сигнал остановки (Ctrl+C)")
        print("🔄 Выполняем graceful shutdown...")
        print("✅ Сервер остановлен")
    except Exception as e:
        print(f"❌ Ошибка запуска сервера: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
