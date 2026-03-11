from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.audit_log import AuditLog
import uuid


async def log_action(
    db: AsyncSession,
    entity_type: str,
    entity_id: str,
    action: str,
    performed_by: str,
    old_value: str = None,
    new_value: str = None,
    ip_address: str = None,
) -> AuditLog:
    log = AuditLog(
        id=str(uuid.uuid4()),
        entity_type=entity_type,
        entity_id=entity_id,
        action=action,
        performed_by=performed_by,
        old_value=old_value,
        new_value=new_value,
        ip_address=ip_address,
    )
    db.add(log)
    await db.commit()
    return log


async def get_audit_trail(db: AsyncSession, entity_id: str) -> list:
    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.entity_id == entity_id)
        .order_by(AuditLog.timestamp.desc())
    )
    return result.scalars().all()
