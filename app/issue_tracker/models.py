from datetime import datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.String(64), unique=True, nullable=False, index=True)
    device_serial = db.Column(db.String(128), unique=True, nullable=False, index=True)
    device_name = db.Column(db.String(255), nullable=False, default="")
    channel_no = db.Column(db.Integer, nullable=False, default=1)
    device_type = db.Column(db.String(128), nullable=False, default="")
    install_location = db.Column(db.String(255), nullable=False, default="")
    status = db.Column(db.String(64), nullable=False, default="启用")
    remarks = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "设备id": self.device_id,
            "设备序列号": self.device_serial,
            "设备名称": self.device_name,
            "通道号": self.channel_no,
            "设备类型": self.device_type,
            "安装位置": self.install_location,
            "状态": self.status,
            "备注": self.remarks,
            "创建时间": self.created_at.strftime("%Y-%m-%d %H:%M:%S")
            if self.created_at
            else "",
            "更新时间": self.updated_at.strftime("%Y-%m-%d %H:%M:%S")
            if self.updated_at
            else "",
        }


class IssueTicket(db.Model):
    __tablename__ = "issue_tickets"

    id = db.Column(db.Integer, primary_key=True)
    ticket_no = db.Column(db.String(64), unique=True, nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    related_device = db.Column(db.String(255), nullable=False)
    current_status = db.Column(db.String(64), nullable=False, default="待处理")
    reporter = db.Column(db.String(255), nullable=False, default="")
    cc_contacts = db.Column(db.Text, nullable=False, default="")
    first_found_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_found_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    notice_count = db.Column(db.Integer, nullable=False, default=1)
    description = db.Column(db.Text, nullable=False, default="")
    scene_screenshot = db.Column(db.Text, nullable=False, default="")
    handling_records = db.Column(db.Text, nullable=False, default="[]")
    review_result = db.Column(db.Text, nullable=False, default="")
    closed_at = db.Column(db.DateTime, nullable=True)
    closed_by = db.Column(db.String(255), nullable=False, default="")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "问题单编号": self.ticket_no,
            "问题标题": self.title,
            "关联设备": self.related_device,
            "当前状态": self.current_status,
            "汇报联系人": self.reporter,
            "抄送联系人": self.cc_contacts,
            "首次发现": self.first_found_at.strftime("%Y-%m-%d %H:%M:%S")
            if self.first_found_at
            else "",
            "最近发现时间": self.last_found_at.strftime("%Y-%m-%d %H:%M:%S")
            if self.last_found_at
            else "",
            "通知次数": self.notice_count,
            "问题描述": self.description,
            "现场截图": self.scene_screenshot,
            "处理记录": self.handling_records,
            "复核结果": self.review_result,
            "关闭时间": self.closed_at.strftime("%Y-%m-%d %H:%M:%S") if self.closed_at else "",
            "关闭人": self.closed_by,
        }
