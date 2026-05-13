#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path
from urllib import error, parse, request


DEFAULT_ENDPOINT = "https://open.ys7.com/api/lapp/voice/send"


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

    parser = argparse.ArgumentParser(description="Send an uploaded YS7 voice file to a device for playback.")
    parser.add_argument(
        "--device-serial",
        default=os.getenv("YS7_DEVICE_SERIAL", ""),
        help="YS7 device serial, defaults to YS7_DEVICE_SERIAL environment variable",
    )
    parser.add_argument(
        "--channel-no",
        type=int,
        default=int(os.getenv("YS7_CHANNEL_NO", "1")),
        help="Device channel number, defaults to YS7_CHANNEL_NO or 1",
    )
    parser.add_argument(
        "--file-url",
        required=True,
        help="Downloaded fileUrl returned by YS7 voice query/upload API",
    )
    parser.add_argument(
        "--voice-name",
        required=True,
        help="Voice name to be played on the device",
    )
    parser.add_argument(
        "--access-token",
        default=os.getenv("YS7_ACCESS_TOKEN", ""),
        help="YS7 access token, defaults to YS7_ACCESS_TOKEN environment variable",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help="YS7 send endpoint",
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
    if not args.device_serial:
        parser.error(
            "missing device serial, pass --device-serial or set YS7_DEVICE_SERIAL in the environment"
        )

    response = post_form(
        endpoint=args.endpoint,
        payload={
            "accessToken": args.access_token,
            "deviceSerial": args.device_serial,
            "channelNo": str(args.channel_no),
            "fileUrl": args.file_url,
            "voiceName": args.voice_name,
        },
        timeout=args.timeout,
    )

    print(json.dumps(response, ensure_ascii=False, indent=2))
    if str(response.get("code")) != "200":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
