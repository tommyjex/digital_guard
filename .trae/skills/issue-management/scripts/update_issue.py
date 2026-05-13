#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from typing import Any
from urllib import error, request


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


def put_json(url: str, payload: dict[str, Any]) -> Any:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="PUT",
    )
    try:
        with request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body}") from exc


def main() -> None:
    parser = argparse.ArgumentParser(description="更新问题单指定字段")
    parser.add_argument("--issue-id", required=True, type=int, help="问题单主键 ID")
    parser.add_argument("--notice-count", type=int, help="通知次数")
    parser.add_argument("--review-result", help="复核结果")
    parser.add_argument("--status", help="当前状态")
    parser.add_argument("--closed-at", help="关闭时间，格式 YYYY-MM-DD HH:MM:SS")
    parser.add_argument("--closed-by", help="关闭人")
    args = parser.parse_args()

    load_env()
    base_url = os.getenv("ISSUE_API_BASE_URL", "http://101.126.86.254:8010").rstrip("/")

    payload: dict[str, Any] = {}
    if args.notice_count is not None:
        payload["通知次数"] = args.notice_count
    if args.review_result is not None:
        payload["复核结果"] = args.review_result
    if args.status is not None:
        payload["当前状态"] = args.status
    if args.closed_at is not None:
        payload["关闭时间"] = args.closed_at
    if args.closed_by is not None:
        payload["关闭人"] = args.closed_by

    if not payload:
        raise SystemExit("至少传入一个可更新字段")

    result = put_json(f"{base_url}/api/issues/{args.issue_id}/update", payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
