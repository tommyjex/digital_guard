import json
from datetime import datetime
from typing import Optional

from flask import Flask, jsonify, render_template, request
from sqlalchemy import or_

from .config import Config
from .models import Device, IssueTicket, db


DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DEFAULT_STATUS = "待处理"
STATUS_OPTIONS = {"待处理", "处理中", "待复核", "已关闭"}


def parse_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    return datetime.strptime(value, DATETIME_FORMAT)


def generate_ticket_no() -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    count = db.session.query(IssueTicket.id).count() + 1
    return f"WT-{timestamp}-{count:04d}"


def normalize_status(value: Optional[str]) -> str:
    status = (value or DEFAULT_STATUS).strip() or DEFAULT_STATUS
    return status if status in STATUS_OPTIONS else DEFAULT_STATUS


def generate_device_id() -> str:
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    count = db.session.query(Device.id).count() + 1
    return f"DEV-{timestamp}-{count:04d}"


def build_issue_from_payload(payload: dict) -> IssueTicket:
    return IssueTicket(
        ticket_no=payload.get("问题单编号") or generate_ticket_no(),
        title=payload.get("问题标题", "").strip(),
        related_device=payload.get("关联设备", "").strip(),
        current_status=normalize_status(payload.get("当前状态")),
        reporter=payload.get("汇报联系人", "").strip(),
        cc_contacts=payload.get("抄送联系人", "").strip(),
        first_found_at=parse_datetime(payload.get("首次发现")) or datetime.now(),
        last_found_at=parse_datetime(payload.get("最近发现时间")) or datetime.now(),
        notice_count=int(payload.get("通知次数", 1) or 1),
        description=payload.get("问题描述", "").strip(),
        scene_screenshot=payload.get("现场截图", "").strip(),
        handling_records=json.dumps(
            payload.get("处理记录", []),
            ensure_ascii=False,
        )
        if isinstance(payload.get("处理记录"), list)
        else str(payload.get("处理记录", "[]")),
        review_result=payload.get("复核结果", "").strip(),
        closed_at=parse_datetime(payload.get("关闭时间")),
        closed_by=payload.get("关闭人", "").strip(),
    )


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_object(Config)
    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/")
    def index():
        return render_template("issues.html")

    @app.get("/api/issues")
    def list_issues():
        keyword = request.args.get("keyword", "").strip()
        status = request.args.get("status", "").strip()

        query = IssueTicket.query.order_by(IssueTicket.last_found_at.desc())
        if keyword:
            like_value = f"%{keyword}%"
            query = query.filter(
                or_(
                    IssueTicket.ticket_no.like(like_value),
                    IssueTicket.title.like(like_value),
                    IssueTicket.related_device.like(like_value),
                )
            )
        if status:
            query = query.filter(IssueTicket.current_status == status)

        return jsonify([issue.to_dict() for issue in query.all()])

    @app.get("/api/issues/<int:issue_id>")
    def get_issue(issue_id: int):
        issue = IssueTicket.query.get_or_404(issue_id)
        return jsonify(issue.to_dict())

    @app.get("/api/issues/status/by-device-serial")
    def get_issue_status_by_device_serial():
        device_serial = request.args.get("deviceSerial", "").strip()
        if not device_serial:
            return jsonify({"message": "deviceSerial 不能为空"}), 400

        issues = (
            IssueTicket.query.filter(IssueTicket.related_device == device_serial)
            .order_by(IssueTicket.last_found_at.desc())
            .all()
        )

        return jsonify(
            {
                "deviceSerial": device_serial,
                "count": len(issues),
                "items": [issue.to_dict() for issue in issues],
            }
        )

    @app.get("/api/devices")
    def list_devices():
        keyword = request.args.get("keyword", "").strip()
        query = Device.query.order_by(Device.created_at.desc())
        if keyword:
            like_value = f"%{keyword}%"
            query = query.filter(
                or_(
                    Device.device_id.like(like_value),
                    Device.device_serial.like(like_value),
                    Device.device_name.like(like_value),
                    Device.install_location.like(like_value),
                )
            )
        return jsonify([device.to_dict() for device in query.all()])

    @app.get("/api/devices/<int:device_id>")
    def get_device(device_id: int):
        device = Device.query.get_or_404(device_id)
        return jsonify(device.to_dict())

    @app.post("/api/devices")
    def create_device():
        payload = request.get_json(force=True)
        device = Device(
            device_id=payload.get("设备id") or generate_device_id(),
            device_serial=payload.get("设备序列号", "").strip(),
            device_name=payload.get("设备名称", "").strip(),
            channel_no=int(payload.get("通道号", 1) or 1),
            device_type=payload.get("设备类型", "").strip(),
            install_location=payload.get("安装位置", "").strip(),
            status=payload.get("状态", "启用").strip() or "启用",
            remarks=payload.get("备注", "").strip(),
        )

        if not device.device_serial:
            return jsonify({"message": "设备序列号不能为空"}), 400

        db.session.add(device)
        db.session.commit()
        return jsonify(device.to_dict()), 201

    @app.put("/api/devices/<int:device_id>")
    def update_device(device_id: int):
        device = Device.query.get_or_404(device_id)
        payload = request.get_json(force=True)

        device.device_serial = payload.get("设备序列号", device.device_serial).strip()
        device.device_name = payload.get("设备名称", device.device_name).strip()
        device.channel_no = int(payload.get("通道号", device.channel_no) or device.channel_no)
        device.device_type = payload.get("设备类型", device.device_type).strip()
        device.install_location = payload.get("安装位置", device.install_location).strip()
        device.status = payload.get("状态", device.status).strip() or device.status
        device.remarks = payload.get("备注", device.remarks).strip()

        if not device.device_serial:
            return jsonify({"message": "设备序列号不能为空"}), 400

        db.session.commit()
        return jsonify(device.to_dict())

    @app.post("/api/issues")
    @app.post("/api/issues/write")
    def create_issue():
        payload = request.get_json(force=True)
        issue = build_issue_from_payload(payload)

        if not issue.title or not issue.related_device:
            return jsonify({"message": "问题标题和关联设备不能为空"}), 400

        db.session.add(issue)
        db.session.commit()
        return jsonify(issue.to_dict()), 201

    @app.put("/api/issues/<int:issue_id>")
    @app.put("/api/issues/<int:issue_id>/update")
    def update_issue(issue_id: int):
        issue = IssueTicket.query.get_or_404(issue_id)
        payload = request.get_json(force=True)

        if "通知次数" in payload and payload.get("通知次数") != "":
            issue.notice_count = int(payload.get("通知次数") or issue.notice_count)
        if "复核结果" in payload:
            issue.review_result = payload.get("复核结果", "").strip()
        if "当前状态" in payload:
            issue.current_status = normalize_status(payload.get("当前状态", issue.current_status))
        if "关闭时间" in payload:
            issue.closed_at = parse_datetime(payload.get("关闭时间")) if payload.get("关闭时间") else None
        if "关闭人" in payload:
            issue.closed_by = payload.get("关闭人", "").strip()

        db.session.commit()
        return jsonify(issue.to_dict())

    @app.post("/api/issues/<int:issue_id>/records")
    def add_record(issue_id: int):
        issue = IssueTicket.query.get_or_404(issue_id)
        payload = request.get_json(force=True)
        record_text = payload.get("content", "").strip()
        operator = payload.get("operator", "").strip()

        if not record_text:
            return jsonify({"message": "处理记录内容不能为空"}), 400

        try:
            records = json.loads(issue.handling_records or "[]")
            if not isinstance(records, list):
                records = []
        except json.JSONDecodeError:
            records = []

        records.append(
            {
                "time": datetime.now().strftime(DATETIME_FORMAT),
                "operator": operator,
                "content": record_text,
            }
        )
        issue.handling_records = json.dumps(records, ensure_ascii=False)
        issue.updated_at = datetime.now()
        db.session.commit()
        return jsonify(issue.to_dict())

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
