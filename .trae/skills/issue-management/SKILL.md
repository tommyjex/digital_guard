---
name: "issue-management"
description: "Manages issue tickets by creating, querying, and updating them through the local backend. Invoke when the user needs ticket write, query, or status update operations."
---

# Issue Management

Use this skill when the user wants to manage patrol issue tickets in the digital security project.

This skill includes three scripts in the same skill folder:

- `scripts/create_issue.py`
- `scripts/query_issue.py`
- `scripts/update_issue.py`

## What It Does

- Creates new issue tickets through the backend API
- Queries issue tickets by device serial number
- Updates issue ticket fields for notification count, review result, status, closed time, and closed by

## Backend API

The scripts call the local issue tracker backend.

- Default base URL: `http://127.0.0.1:8010`
- Environment override: `ISSUE_API_BASE_URL`

## Available Scripts

### 1. Create Issue

Creates a new issue ticket by calling:

- `POST /api/issues/write`

Run:

```bash
.venv/bin/python .trae/skills/issue-management/scripts/create_issue.py \
  --title "北门消防通道堆放纸箱" \
  --device-serial "BF1030755" \
  --status "待处理" \
  --reporter "巡检系统"
```

### 2. Query Issue

Queries issue tickets by device serial number:

- `GET /api/issues/status/by-device-serial?deviceSerial=...`

Run:

```bash
.venv/bin/python .trae/skills/issue-management/scripts/query_issue.py \
  --device-serial "BF1030755"
```

### 3. Update Issue

Updates an existing issue ticket:

- `PUT /api/issues/<issue_id>/update`

Run:

```bash
.venv/bin/python .trae/skills/issue-management/scripts/update_issue.py \
  --issue-id 1 \
  --notice-count 2 \
  --review-result "现场处理中" \
  --status "处理中"
```

## Environment

Optional environment variables:

- `ISSUE_API_BASE_URL`

The scripts will also try to load `.env` automatically from the project root.

## When To Invoke

Invoke this skill when:

- the user wants to create a new issue ticket
- the user wants to query issue tickets by device serial number
- the user wants to update issue ticket processing status
- the user wants to operate the issue tracker backend from scripts
