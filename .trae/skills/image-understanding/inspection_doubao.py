#!/usr/bin/env python3
import argparse
import json
import os
from datetime import datetime
from pathlib import Path


DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
DEFAULT_MODEL = "doubao-seed-2-0-lite-260428"

INSTRUCTIONS = """你是一名园区通道巡检助手。你的任务是基于输入的巡检图片、设备信息和上下文信息，判断当前通道是否存在阻塞，并严格输出结构化结果。

请按照以下要求执行：
1. 结合输入图片内容，识别当前画面中的通道状态。
2. 判断通道是否为“阻塞”或“正常”。
3. 如果存在阻塞，请尽可能描述阻塞物品，例如：纸箱、垃圾桶、杂物车、施工材料、堆放货物、车辆或其他明显影响通行的物体。
4. “设备名称”不得根据图片猜测，必须根据“巡检设备序列号”和“巡检通道号”。
5. “处理状态”默认输出“未处理”，除非输入上下文中明确说明已经处理或无需处理，否则不要输出“已处理”或“无需处理”。
6. “推送主管名称”默认输出空字符串。
7. “备注”如无额外补充，输出空字符串。
8. 如果图片模糊、过暗、严重遮挡或无法判断，请在“识别结果”中明确写出原因，但仍需输出完整字段。
9. 输出必须为合法 JSON，不要输出 Markdown，不要输出解释，不要输出任何额外说明。

字段要求如下：
- 巡检时间：格式必须为 YYYY-MM-DD HH:mm
- 巡检设备序列号：文本
- 巡检通道号：数字
- 设备名称：文本，从长期记忆中的“设备名称”表格获取
- 巡检结果：只能输出“阻塞”或“正常”
- 阻塞物品描述：文本，可选；若无则输出空字符串
- 识别结果：文本，写明图像识别结论、判断依据，以及必要时的不确定性说明
- 处理状态：只能输出“未处理”、“已处理”或“无需处理”，默认“未处理”
- 告警图片链接：可访问的完整 URL
- 推送主管名称：文本，默认空字符串
- 备注：文本，可选；若无则输出空字符串

判断规则：
- 消防通道要求地面完全清空，只要通道地面、门口、通行路径上有任何物品，不管大小、不管看起来是否影响通行，直接判定为“阻塞”，只有地面完全没有任何物品才算“正常”
- 打开的、拆开的、平放的、靠墙放的纸箱都属于阻塞物品，全部纳入检测范围
- 临时放置的工具、散落包装材料、小件杂物等容易漏判的物品，也属于阻塞物品
- 若画面存在一定干扰但仍可判断，按最符合画面的结论输出，并在“识别结果”中说明依据
- 若画面不清晰导致判断可信度较低，也必须输出完整字段，并在“识别结果”中明确说明“图像不清晰，判断可信度较低”

请严格按照以下 JSON 结构输出：
{
  "巡检时间": "YYYY-MM-DD HH:mm",
  "巡检设备序列号": "",
  "巡检通道号": 1,
  "设备名称": "",
  "巡检结果": "正常/阻塞",
  "阻塞物品描述": "",
  "识别结果": "",
  "处理状态": "未处理",
  "告警图片链接": "",
  "推送主管名称": "",
  "备注": ""
}"""


def find_project_root() -> Path:
    candidates = [Path.cwd(), *Path(__file__).resolve().parents]
    for candidate in candidates:
        if (candidate / ".env").exists() or (candidate / "pyproject.toml").exists():
            return candidate
    return Path(__file__).resolve().parent


def load_env_file() -> None:
    project_root = find_project_root()
    for env_path in [Path.cwd() / ".env", project_root / ".env"]:
        if not env_path.exists():
            continue

        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())
        return


def ensure_writable_home() -> None:
    current_home = Path.home()
    ark_dir = current_home / ".ark"

    try:
        ark_dir.mkdir(parents=True, exist_ok=True)
        test_file = ark_dir / ".write_test"
        test_file.write_text("ok", encoding="utf-8")
        test_file.unlink()
    except OSError:
        project_home = find_project_root()
        os.environ["HOME"] = str(project_home)


def load_device_name(memory_path: str, device_serial: str, channel_no: int) -> str:
    if not memory_path:
        return ""

    path = Path(memory_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"设备名称表不存在: {path}")

    data = json.loads(path.read_text(encoding="utf-8"))
    composite_key = f"{device_serial}:{channel_no}"

    if isinstance(data, dict):
        if composite_key in data and isinstance(data[composite_key], str):
            return data[composite_key]
        serial_value = data.get(device_serial)
        if isinstance(serial_value, dict):
            channel_value = serial_value.get(str(channel_no))
            if isinstance(channel_value, str):
                return channel_value
    return ""


def build_user_text(
    inspection_time: str,
    device_serial: str,
    channel_no: int,
    device_name: str,
    alert_image_url: str,
) -> str:
    return (
        "请根据图片和以下上下文执行园区通道巡检，并只返回 JSON。\n"
        f"- 巡检时间: {inspection_time}\n"
        f"- 巡检设备序列号: {device_serial}\n"
        f"- 巡检通道号: {channel_no}\n"
        f"- 设备名称(来自长期记忆表): {device_name}\n"
        f"- 告警图片链接: {alert_image_url}\n"
        "如果设备名称为空，保持空字符串，不要猜测。"
    )


def extract_text_content(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "".join(parts)
    return str(content)


def normalize_json_text(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return text


def main() -> None:
    load_env_file()
    ensure_writable_home()

    parser = argparse.ArgumentParser(description="Use Doubao Seed 2.0 Lite to inspect an EZVIZ patrol image.")
    parser.add_argument("--image-url", required=True, help="Public image URL for model vision input")
    parser.add_argument(
        "--inspection-time",
        default=datetime.now().strftime("%Y-%m-%d %H:%M"),
        help="Inspection time in YYYY-MM-DD HH:mm format",
    )
    parser.add_argument("--device-serial", required=True, help="Inspection device serial")
    parser.add_argument("--channel-no", type=int, required=True, help="Inspection channel number")
    parser.add_argument(
        "--alert-image-url",
        default="",
        help="Alert image URL stored in the output, defaults to image-url",
    )
    parser.add_argument(
        "--device-name-memory",
        default="",
        help="JSON file for device name lookup, supports {'SERIAL:1': '名称'} or nested mapping",
    )
    parser.add_argument(
        "--device-name",
        default="",
        help="Optional direct device name override, higher priority than device-name-memory",
    )
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="ARK base URL")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="ARK model endpoint")
    parser.add_argument(
        "--output",
        default="",
        help="Optional output JSON path",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.2,
        help="Sampling temperature",
    )
    parser.add_argument(
        "--top-p",
        type=float,
        default=0.95,
        help="Top-p value",
    )
    args = parser.parse_args()

    api_key = os.getenv("ARK_API_KEY", "")
    if not api_key:
        parser.error("missing ARK_API_KEY environment variable")

    try:
        from volcenginesdkarkruntime import Ark
    except ImportError as exc:
        raise SystemExit(
            "未安装 volcenginesdkarkruntime，请先执行: pip install volcengine-python-sdk[ark]"
        ) from exc

    if args.device_name:
        device_name = args.device_name
    else:
        device_name = load_device_name(
            memory_path=args.device_name_memory,
            device_serial=args.device_serial,
            channel_no=args.channel_no,
        )

    alert_image_url = args.alert_image_url or args.image_url
    user_text = build_user_text(
        inspection_time=args.inspection_time,
        device_serial=args.device_serial,
        channel_no=args.channel_no,
        device_name=device_name,
        alert_image_url=alert_image_url,
    )

    client = Ark(base_url=args.base_url, api_key=api_key)
    response = client.chat.completions.create(
        model=args.model,
        messages=[
            {
                "role": "system",
                "content": INSTRUCTIONS,
            },
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": args.image_url}},
                    {"type": "text", "text": user_text},
                ],
            }
        ],
        thinking = {"type":"disabled"},
        max_tokens=4096,
    )

    raw_text = extract_text_content(response.choices[0].message.content)
    json_text = normalize_json_text(raw_text)

    try:
        result = json.loads(json_text)
    except json.JSONDecodeError:
        print(json_text)
        raise SystemExit("模型返回内容不是合法 JSON，请检查原始输出")

    if args.output:
        output_path = Path(args.output).expanduser().resolve()
        output_path.write_text(
            json.dumps(result, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
