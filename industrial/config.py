import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]


def settings():
    load_dotenv(ROOT / ".env")
    path = os.getenv("PROJECT_CONFIG", str(ROOT / "configs/base.yaml"))
    return yaml.safe_load(Path(path).read_text())


def location(cfg, key):
    return ROOT / os.getenv(key.upper(), cfg[key])
