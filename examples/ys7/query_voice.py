#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from urllib import error, parse, request


DEFAULT_ENDPOINT = "https://open.ys7.com/api/lapp/voice/query"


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


def post_form(endpoint: str, payload: dict[str, str], timeout: int) -> dict:
    data = parse.urlencode(payload).encode("utf-8")
    req = request.Request(
        endpoint,
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {detail}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Request failed: {exc.reason}") from exc


def main() -> None:
    load_env_file()

    parser = argparse.ArgumentParser(description="Query an uploaded YS7 voice file by voice name.")
    parser.add_argument(
        "--voice-name",
        required=True,
        help="Voice file name to search, supports fuzzy match on YS7 side",
    )
    parser.add_argument(
        "--access-token",
        default=os.getenv("YS7_ACCESS_TOKEN", ""),
        help="YS7 access token, defaults to YS7_ACCESS_TOKEN environment variable",
    )
    parser.add_argument(
        "--page-start",
        type=int,
        default=0,
        help="Page start, defaults to 0",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=10,
        help="Page size, defaults to 10",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help="YS7 query endpoint",
    )
    parser.add_argument(
        "--exact",
        action="store_true",
        help="Require exact voiceName match and fail if not found",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="HTTP timeout in seconds",
    )

    args = parser.parse_args()
    if not args.access_token:
        parser.error(
            "missing YS7 access token, pass --access-token or set YS7_ACCESS_TOKEN in the environment"
        )

    response = post_form(
        endpoint=args.endpoint,
        payload={
            "accessToken": args.access_token,
            "voiceName": args.voice_name,
            "pageStart": str(args.page_start),
            "pageSize": str(args.page_size),
        },
        timeout=args.timeout,
    )

    print(json.dumps(response, ensure_ascii=False, indent=2))
    if str(response.get("code")) != "200":
        raise SystemExit(1)

    items = response.get("data") or []
    if args.exact:
        exact_item = next((item for item in items if item.get("voiceName") == args.voice_name), None)
        if not exact_item:
            raise SystemExit(f"voiceName not found: {args.voice_name}")
        print(f"VOICE_URL={exact_item.get('fileUrl', '')}")
    elif items:
        print(f"VOICE_URL={items[0].get('fileUrl', '')}")


if __name__ == "__main__":
    main()
