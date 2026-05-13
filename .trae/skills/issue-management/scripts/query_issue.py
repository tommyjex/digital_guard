#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from urllib import error, parse, request


def load_env() -> None:
    current = Path(__file__).resolve()
    for parent in current.parents:
        env_file = parent / ".env"
        if not env_file.exists():
            continue
        for line in env_file.read_text(encoding="utf-8").splitlines():
            raw = line.strip()
            if not raw or raw.startswith("#") or "=" not in raw:
                continue
            key, value = raw.split("=", 1)
            key = key.strip()
            value = value.strip().strip("'").strip('"')
            os.environ.setdefault(key, value)
        break


def get_json(url: str):
    req = request.Request(url, method="GET")
    try:
        with request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="按设备序列号查询问题单状态")
    parser.add_argument("--device-serial", required=True, help="设备序列号")
    args = parser.parse_args()

    load_env()
    base_url = os.getenv("ISSUE_API_BASE_URL", "http://101.126.86.254:8010").rstrip("/")
    query = parse.urlencode({"deviceSerial": args.device_serial})
    url = f"{base_url}/api/issues/status/by-device-serial?{query}"
    result = get_json(url)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
