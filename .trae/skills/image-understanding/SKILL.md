---
name: "image-understanding"
description: "Analyzes inspection images with Doubao Seed 2.0 Lite and returns structured JSON. Invoke when the user wants image-based patrol inspection or blockage detection."
---

# Image Understanding

Use this skill when the user wants to inspect a patrol image with `doubao-seed-2-0-lite-260428` and get a structured JSON result for channel blockage detection.

This skill uses the script in the same folder:

- `inspection_doubao.py`

## What It Does

- Accepts an image URL as visual input
- Accepts patrol context such as inspection time, device serial, and channel number
- Optionally loads device names from a JSON memory file
- Calls the ARK multimodal model `doubao-seed-2-0-lite-260428`
- Returns structured JSON for patrol records

## Required Inputs

- `image-url`: public image URL
- `device-serial`: patrol device serial
- `channel-no`: patrol channel number

## Optional Inputs

- `inspection-time`
- `alert-image-url`
- `device-name`
- `device-name-memory`
- `output`

## Required Environment

- `ARK_API_KEY`

The script will try to load `.env` automatically from the project root.

## Output Format

The script returns JSON with these fields:

- `巡检时间`
- `巡检设备序列号`
- `巡检通道号`
- `设备名称`
- `巡检结果`
- `阻塞物品描述`
- `识别结果`
- `处理状态`
- `告警图片链接`
- `推送主管名称`
- `备注`

## How To Run

Run the script directly:

```bash
.venv/bin/python .trae/skills/image-understanding/inspection_doubao.py \
  --image-url "https://example.com/inspection.jpg" \
  --device-serial "BH5681636" \
  --channel-no 1
```

With device name override:

```bash
.venv/bin/python .trae/skills/image-understanding/inspection_doubao.py \
  --image-url "https://example.com/inspection.jpg" \
  --device-serial "BH5681636" \
  --channel-no 1 \
  --device-name "园区北门消防通道"
```

With device name memory file:

```bash
.venv/bin/python .trae/skills/image-understanding/inspection_doubao.py \
  --image-url "https://example.com/inspection.jpg" \
  --device-serial "BH5681636" \
  --channel-no 1 \
  --device-name-memory "/path/to/device-name-memory.json"
```

## Device Name Memory Format

The memory JSON supports either of these forms:

```json
{
  "BH5681636:1": "园区北门消防通道"
}
```

or

```json
{
  "BH5681636": {
    "1": "园区北门消防通道"
  }
}
```

## When To Invoke

Invoke this skill when:

- the user wants to analyze a patrol image
- the user wants to detect whether a channel is blocked
- the user wants a structured inspection JSON from an image
- the user wants to use Doubao vision for image understanding in this project
