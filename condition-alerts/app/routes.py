from datetime import datetime, timezone
from flask import Blueprint, request, current_app, jsonify
from sqlalchemy import select
from .models import db, Asset, Alert
from .errors import APIError
from .data import read_rows
from .logic import RANGES
from .health import assets_health, sensors_health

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

@api.get('/assets')
def assets(): return jsonify(assets_health(current_app.config['AS_OF_TIME'],current_app.config['RULE_SETTINGS'].silent_minutes))

@api.get('/assets/<asset_id>/readings')
def readings(asset_id):
    if db.session.get(Asset,asset_id) is None: raise APIError(404,'Unknown asset')
    indicator = request.args.get('indicator')
    if indicator not in RANGES: raise APIError(400,'Unknown indicator','indicator')
    rows,_ = read_rows(asset_id,indicator,*window(request.args))
    return jsonify([{'reading_time':serial(t),'value':float(v)} for t,v in rows])

@api.get('/health/sensors')
def health():
    return jsonify(serial([{k:v for k,v in row.items() if k!='asset_id'} for row in sensors_health(current_app.config['AS_OF_TIME'],current_app.config['RULE_SETTINGS'].silent_minutes)]))
