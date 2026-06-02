from dataclasses import dataclass
import os

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    postgres_db: str
    postgres_user: str
    postgres_password: str
    postgres_host: str
    postgres_port: int

    @property
    def database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


def load_settings() -> Settings:
    load_dotenv()
    return Settings(
        postgres_db=os.getenv("POSTGRES_DB", "telemetry"),
        postgres_user=os.getenv("POSTGRES_USER", "telemetry"),
        postgres_password=os.getenv("POSTGRES_PASSWORD", "telemetry"),
        postgres_host=os.getenv("POSTGRES_HOST", "localhost"),
        postgres_port=int(os.getenv("POSTGRES_PORT", "5432")),
    )
