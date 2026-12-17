from datetime import datetime, timezone
from flask import Blueprint, request, current_app, jsonify
from sqlalchemy import select
from .models import db, Asset, Alert
from .errors import APIError
from .alerts import confirm, reject
from .data import read_rows
from .logic import RANGES
from .rules import run_rules
from .health import assets_health, sensors_health
from .report import detection_summary

api = Blueprint('api',__name__,url_prefix='/api')

def parse_time(value,field):
    try:
        if not isinstance(value,str) or 'T' not in value and ' ' not in value:
            raise ValueError
        t = datetime.fromisoformat(value.replace('Z','+00:00'))
        return t.astimezone(timezone.utc).replace(tzinfo=None) if t.tzinfo else t
    except (ValueError,OverflowError):
        raise APIError(400,'Expected ISO datetime',field)

def window(values):
    start,end = (parse_time(values.get(k),k) for k in ('from','to'))
    if start>end:
        raise APIError(422,'from must not be after to','from')
    return start,end

def body():
    value = request.get_json(silent=True)
    if not isinstance(value,dict):
        raise APIError(400,'Expected JSON object')
    return value

def serial(value):
    if isinstance(value,datetime): return value.isoformat(sep=' ')
    if isinstance(value,dict): return {k:serial(v) for k,v in value.items()}
    if isinstance(value,list): return [serial(v) for v in value]
    return value

@api.post('/rules/run')
def rules_run(): return run_rules(*window(body()))

@api.get('/assets')
def assets(): return jsonify(assets_health(current_app.config['AS_OF_TIME'],current_app.config['RULE_SETTINGS'].silent_minutes))

@api.get('/assets/<asset_id>/readings')
def readings(asset_id):
    if db.session.get(Asset,asset_id) is None: raise APIError(404,'Unknown asset')
    indicator = request.args.get('indicator')
    if indicator not in RANGES: raise APIError(400,'Unknown indicator','indicator')
    rows,_ = read_rows(asset_id,indicator,*window(request.args))
    return jsonify([{'reading_time':serial(t),'value':float(v)} for t,v in rows])

@api.get('/alerts')
def alerts():
    status = request.args.get('status','open')
    if status not in ('open','confirmed','false_alarm'): raise APIError(400,'Unknown status','status')
    rows = db.session.scalars(select(Alert).where(Alert.status==status).order_by(Alert.raised_at,Alert.alert_id))
    return jsonify([serial({c.name:getattr(a,c.name) for c in Alert.__table__.columns}) for a in rows])

@api.post('/alerts/<int:alert_id>/confirm')
def confirm_alert(alert_id): return serial(confirm(alert_id)),201

@api.post('/alerts/<int:alert_id>/false-alarm')
def false_alarm(alert_id):
    reason = body().get('reason')
    if not isinstance(reason,str) or not reason.strip() or len(reason.strip())>200:
        raise APIError(422,'Reason must contain 1 to 200 characters','reason')
    return reject(alert_id,reason.strip())

@api.get('/health/sensors')
def health():
    return jsonify(serial([{k:v for k,v in row.items() if k!='asset_id'} for row in sensors_health(current_app.config['AS_OF_TIME'],current_app.config['RULE_SETTINGS'].silent_minutes)]))

@api.get('/report/detection')
def report(): return detection_summary(current_app.config["RULE_SETTINGS"].detection_window_days)
