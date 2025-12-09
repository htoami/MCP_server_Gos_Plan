from functools import lru_cache
from pathlib import Path

from dynaconf import Dynaconf  # type: ignore[import-untyped]
from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
)
from pydantic_settings import BaseSettings
from sqlalchemy.engine import URL

__all__ = (
    "ROOT_DIR",
    "App",
    "Broker",
    "Database",
    "GlobalRedis",
    "Logging",
    "Middleware",
    "Pulsar",
    "Redis",
    "Settings",
    "load_settings",
    "settings",
)

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


class App(BaseModel):
    """Application configuration."""

    title: str
    version: str
    root_path: str
    frontend_url: str
    default_redirect_url: str
    debug: bool
    secret_key: str
    port: int = 8000
    workers: int | None = None

    @staticmethod
    def __parse_version_from_pyproject_toml() -> str:
        """Parse version from pyproject.toml file."""
        try:
            with open("pyproject.toml") as f:
                for line in f:
                    if line.startswith("version ="):
                        return line.split("=")[1].strip().strip('"')
        except FileNotFoundError:
            return "0.0.0"

        return "0.0.0"

    @model_validator(mode="after")
    def set_version_from_pyproject(self) -> "App":
        """Post-initialization to set default values."""
        temp = self.version
        parsed_version = self.__parse_version_from_pyproject_toml()

        if parsed_version != "0.0.0":
            self.version = parsed_version
        elif self.version == "0.0.0":
            self.version = temp

        return self


class Logging(BaseModel):
    """Logging configuration."""

    level: str
    json_enabled: bool
    extra_context: bool
    ignore_paths: list[str]
    log_dir: str | None = None


class Middleware(BaseModel):
    """Middleware configuration."""

    cors: bool
    allow_origins: list[str]
    allow_credentials: bool
    allow_methods: list[str]
    allow_headers: list[str]


class Database(BaseModel):
    """Database configuration."""

    model_config = {"arbitrary_types_allowed": True}

    engine: str
    driver: str
    user: str
    password: str
    host: str
    port: int
    database: str
    target_schema: str = "public"
    url: URL = Field(default=None, init=False)  # type: ignore[assignment]

    @field_validator("engine")
    @classmethod
    def validate_engine(cls, v: str) -> str:
        """Validate models engine."""
        if v not in ("postgresql", "mysql", "sqlite"):
            raise ValueError(
                "Unsupported models engine. Supported engines are: "
                "postgresql, mysql, sqlite"
            )
        return v

    @model_validator(mode="after")
    def prepare_database_url(self) -> "Database":
        """Prepare models URL and handle SQLite special case."""
        if self.engine == "sqlite":
            self.user = ""
            self.password = ""
            self.host = ""
            self.port = 0

        # Create SQLAlchemy URL object
        self.url = URL.create(
            drivername=self.engine + ("+" + self.driver) if self.driver else "",
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.database,
        )

        return self


class Redis(BaseModel):
    """Redis configuration."""

    host: str
    port: int
    password: str
    db: int = 0


class Broker(BaseModel):
    host: str
    port: int
    token: str


class PulsarRedis(BaseModel):
    """Redis configuration."""

    db: int
    username: str
    password: str


class GlobalRedis(BaseModel):
    """Redis configuration."""

    host: str
    port: int

    pulsar: PulsarRedis


class Pulsar(BaseModel):
    """Pulsar configuration."""

    enabled: bool = True
    service_url: str
    io_threads: int
    message_listener_threads: int
    client_certificate_path: str | None
    client_certificate_key_path: str | None
    tls_trust_certs_file_path: str | None
    tls_allow_insecure_connection: bool
    tls_validate_hostname: bool
    allow_non_tls: bool

    @model_validator(mode="after")
    def validate_tls(self) -> "Pulsar":
        """Validate TLS settings."""

        # Skip validation if Pulsar is disabled
        if not self.enabled:
            return self

        if not self.allow_non_tls:
            if not self.service_url.startswith(("pulsar+ssl://", "https://")):
                raise ValueError(
                    "TLS is required for non-local Pulsar services"
                )

            if (
                not self.client_certificate_path
                or not self.client_certificate_key_path
            ):
                raise ValueError(
                    "Client certificate and key paths must be provided for TLS"
                )

        return self


class Settings(BaseSettings):
    """Main configuration class."""

    app: App
    logging: Logging
    middleware: Middleware
    database: Database
    redis: Redis
    global_redis: GlobalRedis
    broker: Broker
    pulsar: Pulsar

    # skip extra validation for Dynaconf compatibility
    model_config = {
        "extra": "allow",  # Allow extra fields for Dynaconf compatibility
    }


@lru_cache(maxsize=1)
def load_settings(settings_dir: str | Path | None = None) -> Settings:
    """Load configuration from YAML files using Dynaconf.

    Args:
        settings_dir: Directory containing settings.yml and secrets.yml files.
            Default is the project root directory.

    Returns:
        Settings: Config Pydantic model instance with all settings.
    """
    if settings_dir is None:
        settings_dir = ROOT_DIR

    settings_path = (
        Path(settings_dir) if isinstance(settings_dir, str) else settings_dir
    )

    settings_file = settings_path / "settings.yml"
    secrets_file = settings_path / ".secrets.yml"

    # Check if settings file exists
    if not settings_file.exists():
        raise FileNotFoundError(f"Settings file not found: {settings_file}")

    # Prepare list of configuration files
    config_files = [str(settings_file)]
    if secrets_file.exists():
        config_files.append(str(secrets_file))

    # Load configuration using Dynaconf
    dynaconf_settings = Dynaconf(
        settings_files=config_files,
        envvar_prefix="NAL_",
        load_dotenv=True,
        merge_enabled=True,
    )

    # Convert Dynaconf settings to a regular dictionary
    config_data = {k.lower(): v for k, v in dynaconf_settings.to_dict().items()}

    # Create Settings instance directly from config data
    return Settings.model_validate(config_data)


settings = load_settings()
