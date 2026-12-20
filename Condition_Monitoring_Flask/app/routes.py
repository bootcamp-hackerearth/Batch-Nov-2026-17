from datetime import datetime
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError
from .extensions import db
from .models import Asset, Alert, Sensor, SensorReading, WorkOrder
from .logic import (run_rules, confirm_alert, reject_alert, sensor_health,
                    asset_health, detection_summary, readings_for, parse_datetime,
                    ValidationError, NotFoundError, ConflictError)

api = Blueprint('api', __name__, url_prefix='/api')
web = Blueprint('web', __name__)

def error(message, status):
    return jsonify({'error': message}), status

def json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ValidationError('Request body must be a JSON object.')
    return body

def alert_json(a):
    return {'alert_id': a.alert_id, 'asset_id': a.asset_id, 'indicator': a.indicator,
            'alert_type': a.alert_type, 'first_reading_time': a.first_reading_time.isoformat(sep=' '),
            'last_reading_time': a.last_reading_time.isoformat(sep=' ') if a.last_reading_time else None,
            'raised_at': a.raised_at.isoformat(sep=' ') if a.raised_at else None,
            'status': a.status, 'false_alarm_reason': a.false_alarm_reason,
            'work_order_id': a.work_order_id}

@api.errorhandler(ValidationError)
def validation_error(exc): return error(str(exc), 422)
@api.errorhandler(NotFoundError)
def missing_error(exc): return error(str(exc), 404)
@api.errorhandler(ConflictError)
def conflict_error(exc): return error(str(exc), 409)

# 1. POST /api/rules/run
@api.post('/rules/run')
def rules_run():
    body = json_body()
    if 'from' not in body or 'to' not in body:
        raise ValidationError("Both 'from' and 'to' are required.")
    result = run_rules(body['from'], body['to'], current_app.config['TREND_FACTOR'],
                       current_app.config['CONSECUTIVE_READINGS'])
    return jsonify(result), 200

# 2. GET /api/assets
@api.get('/assets')
def assets_list():
    return jsonify(asset_health(current_app.config['AS_OF_TIME']))

# 3. GET /api/assets/<asset_id>/readings
@api.get('/assets/<string:asset_id>/readings')
def asset_readings(asset_id):
    asset = db.session.get(Asset, asset_id)
    if not asset: return error('Unknown asset_id.', 404)
    indicator = request.args.get('indicator')
    if not indicator: return error("Query parameter 'indicator' is required.", 400)
    if indicator not in {'vibration_rms', 'temperature', 'current'}:
        return error('Unknown indicator. Use vibration_rms, temperature or current.', 400)
    start = parse_datetime(request.args['from']) if request.args.get('from') else None
    end = parse_datetime(request.args['to']) if request.args.get('to') else None
    if start and end and start > end: raise ValidationError("'from' must be earlier than or equal to 'to'.")
    rows, invalid, total = readings_for(asset_id, indicator, start, end)
    return jsonify({'asset_id': asset_id, 'indicator': indicator, 'readings': [
        {'reading_time': r.reading_time.isoformat(sep=' '), 'value': float(r.value)} for r in rows],
        'invalid_readings': invalid, 'readings_read': total})

# 4. GET /api/alerts?status=open
@api.get('/alerts')
def alerts_list():
    status = request.args.get('status')
    allowed = {'open', 'confirmed', 'false_alarm'}
    query = Alert.query.order_by(Alert.raised_at.desc())
    if status:
        if status not in allowed: return error('Unknown status. Use open, confirmed or false_alarm.', 400)
        query = query.filter_by(status=status)
    if request.args.get('asset_id'):
        query = query.filter_by(asset_id=request.args['asset_id'])
    return jsonify([alert_json(a) for a in query.all()])

# 5. POST /api/alerts/<alert_id>/confirm
@api.post('/alerts/<int:alert_id>/confirm')
def alert_confirm(alert_id):
    wo = confirm_alert(alert_id)
    return jsonify({'work_order_id': wo.work_order_id, 'priority': wo.priority,
                    'created_at': wo.created_at.isoformat(sep=' '),
                    'due_by': wo.due_by.isoformat(sep=' '), 'status': wo.status}), 201

# 6. POST /api/alerts/<alert_id>/false-alarm
@api.post('/alerts/<int:alert_id>/false-alarm')
def alert_false_alarm(alert_id):
    body = json_body()
    alert = reject_alert(alert_id, body.get('reason'))
    return jsonify({'alert_id': alert.alert_id, 'status': alert.status,
                    'false_alarm_reason': alert.false_alarm_reason}), 200

# 7. GET /api/health/sensors
@api.get('/health/sensors')
def sensors_health():
    return jsonify(sensor_health(current_app.config['AS_OF_TIME']))

# 8. GET /api/report/detection
@api.get('/report/detection')
def report_detection():
    return jsonify(detection_summary())

# Sprint 2 CRUD extension endpoints: preserve the supplied plant data model.
@api.post('/v1/assets')
def create_asset():
    body = json_body()
    required = ('asset_id', 'name', 'asset_class', 'criticality')
    if any(not body.get(k) for k in required): raise ValidationError('asset_id, name, asset_class and criticality are required.')
    if body['asset_class'] not in {'I', 'II'} or body['criticality'] not in {'A', 'B', 'C'}:
        raise ValidationError('asset_class must be I or II; criticality must be A, B or C.')
    if db.session.get(Asset, body['asset_id']): return error('Asset already exists.', 409)
    asset = Asset(asset_id=body['asset_id'], name=body['name'], asset_class=body['asset_class'],
                  criticality=body['criticality'], zone=body.get('zone'))
    db.session.add(asset); db.session.commit()
    return jsonify({'asset_id': asset.asset_id, 'message': 'Asset created'}), 201

@api.get('/v1/assets/<string:asset_id>')
def get_asset(asset_id):
    a = db.session.get(Asset, asset_id)
    if not a: return error('Asset not found.', 404)
    return jsonify({'asset_id': a.asset_id, 'name': a.name, 'asset_class': a.asset_class,
                    'criticality': a.criticality, 'zone': a.zone})

@api.put('/v1/assets/<string:asset_id>')
def update_asset(asset_id):
    a = db.session.get(Asset, asset_id)
    if not a: return error('Asset not found.', 404)
    body = json_body()
    if 'name' in body: a.name = str(body['name']).strip()
    if 'asset_class' in body:
        if body['asset_class'] not in {'I', 'II'}: raise ValidationError('asset_class must be I or II.')
        a.asset_class = body['asset_class']
    if 'criticality' in body:
        if body['criticality'] not in {'A', 'B', 'C'}: raise ValidationError('criticality must be A, B or C.')
        a.criticality = body['criticality']
    if 'zone' in body: a.zone = body['zone']
    db.session.commit()
    return jsonify({'asset_id': a.asset_id, 'message': 'Asset updated'})

@api.delete('/v1/assets/<string:asset_id>')
def delete_asset(asset_id):
    a = db.session.get(Asset, asset_id)
    if not a: return error('Asset not found.', 404)
    if a.sensors or a.alerts: return error('Asset cannot be deleted while dependent sensors or alerts exist.', 409)
    db.session.delete(a); db.session.commit()
    return jsonify({'message': 'Asset deleted'})

@api.get('/v1/assets/<string:asset_id>/health')
def asset_health_detail(asset_id):
    a = db.session.get(Asset, asset_id)
    if not a: return error('Asset not found.', 404)
    health = next(x for x in asset_health(current_app.config['AS_OF_TIME']) if x['asset_id'] == asset_id)
    return jsonify(health)

@web.get('/')
def api_home():
    """Return a JSON health/info response; the HTML dashboard is out of scope."""
    return jsonify({
        'status': 'running',
        'application': 'MFG-CP-05 Condition Monitoring API',
        'message': 'Development server is running. Use the REST API endpoints.',
        'api_base': '/api'
    }), 200
