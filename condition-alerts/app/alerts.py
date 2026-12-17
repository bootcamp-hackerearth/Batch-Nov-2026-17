from datetime import datetime, timezone
from sqlalchemy import select
from .models import db, Alert, Asset, WorkOrder
from .logic import order_terms

from .errors import APIError

def lock_open(alert_id):
    aid = db.session.scalar(select(Alert.asset_id).where(Alert.alert_id==alert_id))
    if aid is None:
        raise APIError(404,'Unknown alert')
    asset = db.session.scalar(select(Asset).where(Asset.asset_id==aid).with_for_update())
    alert = db.session.scalar(select(Alert).where(Alert.alert_id==alert_id).with_for_update().execution_options(populate_existing=True))
    if alert is None or asset is None:
        raise APIError(404,'Unknown alert')
    if alert.status!='open':
        raise APIError(409,'Alert has already been reviewed')
    return alert,asset

def confirm(alert_id, now=None):
    alert,asset = lock_open(alert_id)
    now = now or datetime.now(timezone.utc).replace(tzinfo=None,microsecond=0)
    priority,due = order_terms(asset.criticality,now)
    order = WorkOrder(alert_id=alert.alert_id,asset_id=asset.asset_id,priority=priority,created_at=now,due_by=due,status='open')
    db.session.add(order)
    db.session.flush()
    alert.status='confirmed'
    alert.work_order_id=order.work_order_id
    result = {'work_order_id':order.work_order_id,'priority':priority,'due_by':due}
    db.session.commit()
    return result

def reject(alert_id,reason):
    alert,_ = lock_open(alert_id)
    alert.status='false_alarm'
    alert.false_alarm_reason=reason
    db.session.commit()
    return {'status':'false_alarm'}
