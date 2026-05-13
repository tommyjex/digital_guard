---
name: "ys7-voice-play"
description: "Queries a YS7 uploaded voice file by name and sends it to a device for playback. Invoke when user wants to find a voice file URL and play it on a YS7 device."
---

# YS7 Voice Play

Use this skill when the user wants to:

- Find a YS7 uploaded voice file by its `voiceName`
- Get the corresponding `fileUrl`
- Send that voice file to a YS7 device for playback

This skill follows a fixed two-step flow:

1. Query the uploaded voice file by name
2. Send the queried file URL to a target device for playback

## Required Inputs

Before running, collect or confirm:

- `voiceName`: the uploaded YS7 voice file name, for example `zh_female_vv_uranus_bigtts_session_0`
- `deviceSerial`: target device serial number
- `channelNo`: target device channel number, default `1`
- `YS7_ACCESS_TOKEN`: YS7 access token

Optional environment variables:

- `YS7_DEVICE_SERIAL`
- `YS7_CHANNEL_NO`

## API Mapping

### Step 1: Query Voice File

- Endpoint: `POST https://open.ys7.com/api/lapp/voice/query`
- Purpose: query uploaded voice files
- Required parameter: `accessToken`
- Common parameters:
  - `voiceName`
  - `pageStart`
  - `pageSize`

Use the helper script:

```bash
.venv/bin/python examples/ys7/query_voice.py \
  --voice-name "zh_female_vv_uranus_bigtts_session_0" \
  --exact
```

Expected output includes:

- full JSON response
- a `VOICE_URL=...` line when a match is found

## Match Rule

- Prefer an exact `voiceName` match
- If multiple fuzzy matches exist, do not guess
- Ask the user which item to use if exact match is unavailable
- If no match is found, stop and report that the file must be uploaded first

### Step 2: Send Voice To Device

- Endpoint: `POST https://open.ys7.com/api/lapp/voice/send`
- Purpose: send an uploaded voice file to a device for playback
- The device must support `support_talk=1` or `support_talk=3`
- Common parameters:
  - `accessToken`
  - `deviceSerial`
  - `channelNo`
  - `fileUrl`
  - `voiceName`

Use the helper script:

```bash
.venv/bin/python examples/ys7/send_voice.py \
  --device-serial "<DEVICE_SERIAL>" \
  --channel-no 1 \
  --voice-name "zh_female_vv_uranus_bigtts_session_0" \
  --file-url "<VOICE_URL>"
```

## End-To-End Procedure

1. Confirm `voiceName`
2. Confirm `deviceSerial` and `channelNo`
3. Run `examples/ys7/query_voice.py` with `--exact`
4. Extract `VOICE_URL`
5. Run `examples/ys7/send_voice.py` with the resolved `VOICE_URL`
6. Return the query result and playback result to the user

## Failure Handling

- If the query API returns non-`200`, report the API response directly
- If the send API returns non-`200`, report the API response directly
- If `accessToken` is missing or expired, ask the user to refresh `YS7_ACCESS_TOKEN`
- If the device is offline or unsupported, tell the user playback cannot proceed

## Repo Paths

- Query helper: `examples/ys7/query_voice.py`
- Send helper: `examples/ys7/send_voice.py`
- Upload helper: `examples/ys7/upload_voice.py`

## Example

Query:

```bash
.venv/bin/python examples/ys7/query_voice.py \
  --voice-name "zh_female_vv_uranus_bigtts_session_0" \
  --exact
```

Send:

```bash
.venv/bin/python examples/ys7/send_voice.py \
  --device-serial "D12345678" \
  --channel-no 1 \
  --voice-name "zh_female_vv_uranus_bigtts_session_0" \
  --file-url "https://example.com/voice.aac"
```
