from sqlalchemy.orm import Session

from app.models.admin_audit_log import AdminAuditLog
from app.repositories.base_repository import BaseRepository


class AdminAuditRepository(BaseRepository):

    def __init__(self):

        super().__init__(AdminAuditLog)

    def create_log(
        self,
        db: Session,
        admin_user_id: int,
        affected_user_id: int,
        action: str,
        description: str,
    ):

        audit_log = AdminAuditLog(
            admin_user_id=admin_user_id,
            affected_user_id=affected_user_id,
            action=action,
            description=description,
        )

        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)

        return audit_log

    def get_all(
        self,
        db: Session,
    ):

        return (
            db.query(AdminAuditLog)
            .order_by(AdminAuditLog.created_at.desc())
            .all()
        )


admin_audit_repository = AdminAuditRepository()