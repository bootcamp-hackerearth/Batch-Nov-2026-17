from datetime import datetime, timedelta
from app.extensions import db
from app.models import Asset, Sensor, SensorReading, Threshold, Alert, WorkOrder, FailureRecord
from app.logic import run_rules, confirm_alert, reject_alert, sensor_health, detection_summary, ValidationError, ConflictError

def seed_base(asset_id='A-101', asset_class='II', criticality='A', indicator='vibration_rms'):
    a=Asset(asset_id=asset_id,name='Test asset',asset_class=asset_class,criticality=criticality,zone='Z1')
    s=Sensor(sensor_id='S-1',asset_id=asset_id,indicator=indicator,unit='mm/s')
    db.session.add_all([a,s]); db.session.flush()
    db.session.add(Threshold(indicator=indicator,asset_class=asset_class,limit_value=7.1 if asset_class=='II' else 4.5))
    db.session.commit(); return a,s

def add_reading(sensor_id, when, value):
    db.session.add(SensorReading(sensor_id=sensor_id,reading_time=when,value=value))

def test_threshold_three_consecutive_creates_one_alert(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    for i,v in enumerate([7.2,7.3,7.4]): add_reading('S-1',t+timedelta(minutes=10*i),v)
    db.session.commit(); result=run_rules(t,t+timedelta(hours=1))
    assert result['alerts_created']==1
    alert=Alert.query.one(); assert alert.first_reading_time==t
    assert alert.last_reading_time==t+timedelta(minutes=20)

def test_two_high_then_normal_does_not_alert(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    for i,v in enumerate([7.2,7.3,7.0]): add_reading('S-1',t+timedelta(minutes=10*i),v)
    db.session.commit(); assert run_rules(t,t+timedelta(hours=1))['alerts_created']==0

def test_gap_breaks_consecutive_sequence(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    for i,v in zip([0,1,3],[7.2,7.3,7.4]): add_reading('S-1',t+timedelta(minutes=10*i),v)
    db.session.commit(); assert run_rules(t,t+timedelta(hours=1))['alerts_created']==0

def test_invalid_is_counted_and_excluded(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    for i,v in enumerate([7.2,-1,7.3,7.4]): add_reading('S-1',t+timedelta(minutes=10*i),v)
    db.session.commit(); result=run_rules(t,t+timedelta(hours=1))
    assert result['invalid_readings']==1 and result['alerts_created']==0

def test_no_duplicate_open_alert_on_rerun(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    for i in range(3): add_reading('S-1',t+timedelta(minutes=10*i),7.5)
    db.session.commit(); run_rules(t,t+timedelta(hours=1)); run_rules(t,t+timedelta(hours=1))
    assert Alert.query.count()==1

def test_trend_alert(app):
    seed_base(); Threshold.query.filter_by(indicator='vibration_rms',asset_class='II').update({'limit_value':100}); db.session.commit(); t=datetime(2026,6,1,0,0)
    for i in range(144): add_reading('S-1',t+timedelta(minutes=10*i),10)
    for i in range(6): add_reading('S-1',t+timedelta(minutes=10*(144+i)),14)
    db.session.commit(); result=run_rules(t,t+timedelta(days=2))
    assert result['alerts_created']==1 and Alert.query.one().alert_type=='trend'

def test_trend_not_triggered(app):
    seed_base(); Threshold.query.filter_by(indicator='vibration_rms',asset_class='II').update({'limit_value':100}); db.session.commit(); t=datetime(2026,6,1,0,0)
    for i in range(144): add_reading('S-1',t+timedelta(minutes=10*i),10)
    for i in range(6): add_reading('S-1',t+timedelta(minutes=10*(144+i)),12)
    db.session.commit(); assert run_rules(t,t+timedelta(days=2))['alerts_created']==0

def test_confirm_work_order_priority_and_due_time(app):
    seed_base(criticality='A'); t=datetime(2026,6,12,8,0)
    a=Alert(asset_id='A-101',indicator='vibration_rms',alert_type='threshold',first_reading_time=t,raised_at=t,status='open')
    db.session.add(a); db.session.commit(); wo=confirm_alert(a.alert_id,now=t)
    assert wo.priority=='P1' and wo.due_by==t+timedelta(hours=24)
    assert Alert.query.one().status=='confirmed'

def test_second_confirmation_conflicts(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    a=Alert(asset_id='A-101',indicator='vibration_rms',alert_type='threshold',first_reading_time=t,status='open')
    db.session.add(a); db.session.commit(); confirm_alert(a.alert_id,now=t)
    try: confirm_alert(a.alert_id,now=t)
    except ConflictError: pass
    else: assert False, 'Expected conflict'
    assert WorkOrder.query.count()==1

def test_false_alarm_requires_reason(app):
    seed_base(); t=datetime(2026,6,12,8,0)
    a=Alert(asset_id='A-101',indicator='vibration_rms',alert_type='threshold',first_reading_time=t,status='open')
    db.session.add(a); db.session.commit()
    try: reject_alert(a.alert_id,' ')
    except ValueError: pass
    else: assert False, 'Expected validation error'
    assert reject_alert(a.alert_id,'Checked manually').status=='false_alarm'

def test_silent_sensor_over_30_minutes(app):
    seed_base(); t=datetime(2026,6,30,10,0)
    add_reading('S-1',t-timedelta(minutes=35),5); db.session.commit()
    assert sensor_health(t)[0]['status']=='silent'

def test_detection_summary_14_day_window(app):
    seed_base(); t=datetime(2026,6,20,16,0)
    db.session.add(FailureRecord(asset_id='A-101',failed_at=t,failure_mode='bearing'))
    db.session.add(Alert(asset_id='A-101',indicator='vibration_rms',alert_type='threshold',first_reading_time=t-timedelta(days=10),raised_at=t-timedelta(days=10),status='open'))
    db.session.commit(); result=detection_summary()
    assert result['failures']==1 and result['detected']==1

def test_invalid_date_range_returns_validation_error(app):
    try: run_rules('2026-06-30','2026-06-01')
    except ValidationError: pass
    else: assert False, 'Expected validation error'
