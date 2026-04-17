from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class AppConfig:
    environment: str
    aws_region: str
    source_bucket: str
    landing_prefix: str
    curated_prefix: str
    glue_database: str
    job_bookmark_option: str = "job-bookmark-enable"
    log_level: str = "INFO"


def load_config(env: str) -> AppConfig:
    config_path = Path(__file__).resolve().parents[2] / "configs" / f"{env}.yml"
    if not config_path.exists():
        raise FileNotFoundError(f"Missing config file: {config_path}")

    with config_path.open("r", encoding="utf-8") as f:
        data: dict[str, Any] = yaml.safe_load(f)

    return AppConfig(**data)
