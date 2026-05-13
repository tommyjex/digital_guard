#!/usr/bin/env python3
import argparse
import json
import mimetypes
import os
import uuid
from pathlib import Path
from urllib import error, request


DEFAULT_ENDPOINT = "https://open.ys7.com/api/lapp/voice/upload"
SUPPORTED_SUFFIXES = {".wav", ".mp3", ".aac"}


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


def guess_default_audio_file() -> str:
    candidates = [
        Path.cwd() / "zh_female_vv_uranus_bigtts_session_0.mp3",
        Path(__file__).resolve().parents[2] / "zh_female_vv_uranus_bigtts_session_0.mp3",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return ""


def encode_multipart_formdata(fields: dict[str, str], file_field: str, file_path: Path) -> tuple[bytes, str]:
    boundary = f"----YS7Boundary{uuid.uuid4().hex}"
    chunks: list[bytes] = []

    for key, value in fields.items():
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("utf-8"),
                f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode("utf-8"),
                str(value).encode("utf-8"),
                b"\r\n",
            ]
        )

    content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    chunks.extend(
        [
            f"--{boundary}\r\n".encode("utf-8"),
            (
                f'Content-Disposition: form-data; name="{file_field}"; '
                f'filename="{file_path.name}"\r\n'
            ).encode("utf-8"),
            f"Content-Type: {content_type}\r\n\r\n".encode("utf-8"),
            file_path.read_bytes(),
            b"\r\n",
            f"--{boundary}--\r\n".encode("utf-8"),
        ]
    )

    return b"".join(chunks), boundary


def upload_voice(
    endpoint: str,
    access_token: str,
    file_path: Path,
    voice_name: str,
    force: bool,
    timeout: int,
) -> dict:
    fields = {
        "accessToken": access_token,
        "voiceName": voice_name,
        "force": str(force).lower(),
    }
    body, boundary = encode_multipart_formdata(fields, "voiceFile", file_path)
    req = request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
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

    parser = argparse.ArgumentParser(description="Upload a local audio file to EZVIZ voice library.")
    parser.add_argument(
        "--file",
        default=os.getenv("YS7_AUDIO_FILE", "") or guess_default_audio_file(),
        help="Audio file path, defaults to YS7_AUDIO_FILE or the generated mp3 in project root",
    )
    parser.add_argument(
        "--access-token",
        default=os.getenv("YS7_ACCESS_TOKEN", ""),
        help="YS7 access token, defaults to YS7_ACCESS_TOKEN environment variable",
    )
    parser.add_argument(
        "--voice-name",
        default="",
        help="Voice name in YS7, defaults to the local file stem",
    )
    parser.add_argument(
        "--endpoint",
        default=DEFAULT_ENDPOINT,
        help="YS7 upload endpoint",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace the existing voice when voiceName already exists",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=60,
        help="HTTP timeout in seconds",
    )

    args = parser.parse_args()

    if not args.access_token:
        parser.error(
            "missing YS7 access token, pass --access-token or set YS7_ACCESS_TOKEN in the environment"
        )
    if not args.file:
        parser.error("missing audio file, pass --file or set YS7_AUDIO_FILE in the environment")

    file_path = Path(args.file).expanduser().resolve()
    if not file_path.is_file():
        parser.error(f"audio file does not exist: {file_path}")
    if file_path.suffix.lower() not in SUPPORTED_SUFFIXES:
        parser.error("unsupported audio format, expected one of: wav, mp3, aac")

    voice_name = args.voice_name or file_path.stem
    response = upload_voice(
        endpoint=args.endpoint,
        access_token=args.access_token,
        file_path=file_path,
        voice_name=voice_name,
        force=args.force,
        timeout=args.timeout,
    )

    print(json.dumps(response, ensure_ascii=False, indent=2))
    if str(response.get("code")) != "200":
        raise SystemExit(1)

    data = response.get("data") or {}
    print(f"Uploaded voice name: {data.get('name', voice_name)}")
    print(f"Download URL: {data.get('url', '')}")


if __name__ == "__main__":
    main()
