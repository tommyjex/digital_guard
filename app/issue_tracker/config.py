import os
from pathlib import Path

from sqlalchemy.engine import URL


def load_env_file() -> None:
    for env_path in [Path.cwd() / ".env", Path(__file__).resolve().parents[2] / ".env"]:
        if not env_path.exists():
            continue

        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())
        return


load_env_file()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "digital-security-issue-tracker")
    DB_HOST = os.getenv("DB_HOST", "mysql-f4d4d1585fb1-public.rds.volces.com")
    DB_USER = os.getenv("DB_USER", "xujianhua")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "SHanghai1@")
    DB_NAME = os.getenv("DB_NAME", "security-guard")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))

    SQLALCHEMY_DATABASE_URI = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        query={"charset": "utf8mb4"},
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
