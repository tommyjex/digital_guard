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


def post_json(url: str, payload: dict[str, Any]) -> Any:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"HTTP {exc.code}: {body}") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="写入问题单")
    parser.add_argument("--ticket-no", help="问题单编号，不传则后端自动生成")
    parser.add_argument("--title", required=True, help="问题标题")
    parser.add_argument("--device-serial", required=True, help="关联设备序列号")
    parser.add_argument("--status", default="待处理", help="当前状态")
    parser.add_argument("--reporter", default="", help="汇报联系人")
    parser.add_argument("--cc-contacts", default="", help="抄送联系人")
    parser.add_argument("--first-found", default="", help="首次发现时间，格式 YYYY-MM-DD HH:MM:SS")
    parser.add_argument("--last-found", default="", help="最近发现时间，格式 YYYY-MM-DD HH:MM:SS")
    parser.add_argument("--notice-count", type=int, default=1, help="通知次数")
    parser.add_argument("--description", default="", help="问题描述")
    parser.add_argument("--scene-screenshot", default="", help="现场截图 URL")
    parser.add_argument("--handling-records", default="[]", help="处理记录 JSON 数组字符串")
    parser.add_argument("--review-result", default="", help="复核结果")
    parser.add_argument("--closed-at", default="", help="关闭时间，格式 YYYY-MM-DD HH:MM:SS")
    parser.add_argument("--closed-by", default="", help="关闭人")
    return parser.parse_args()


def main() -> None:
    load_env()
    args = parse_args()
    base_url = os.getenv("ISSUE_API_BASE_URL", "http://101.126.86.254:8010").rstrip("/")

    try:
        handling_records = json.loads(args.handling_records)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"--handling-records 不是合法 JSON: {exc}") from exc

    payload = {
        "问题单编号": args.ticket_no or "",
        "问题标题": args.title,
        "关联设备": args.device_serial,
        "当前状态": args.status,
        "汇报联系人": args.reporter,
        "抄送联系人": args.cc_contacts,
        "首次发现": args.first_found,
        "最近发现时间": args.last_found,
        "通知次数": args.notice_count,
        "问题描述": args.description,
        "现场截图": args.scene_screenshot,
        "处理记录": handling_records,
        "复核结果": args.review_result,
        "关闭时间": args.closed_at,
        "关闭人": args.closed_by,
    }

    result = post_json(f"{base_url}/api/issues/write", payload)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
