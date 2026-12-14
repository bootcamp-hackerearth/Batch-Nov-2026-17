from datetime import datetime, timedelta
import pytest
import main
from storage import save_records, load_records
from ingest.readings import ingest_readings
from models.entities import Reading, WindowFeature
from detection.health import check_sensor_health
from evaluation.metrics import evaluate_alerts

def test_duplicate_and_wrong_sensor():
    save_records('assets',[{'asset_id':'A','sensors':[{'sensor_id':'S','indicator':'current'}]}])
    r=Reading('S','A','current','2026-01-01T10:00:00',2)
    assert ingest_readings([r,r]) == (1,0)
    assert ingest_readings([r]) == (0,0)
    with pytest.raises(ValueError):
        ingest_readings([Reading('S','B','current',r.ts,2)])
    assert len(load_records('readings'))==1

def test_gap_breaks_persistence(monkeypatch):
    save_records('assets',[{'asset_id':'A','class':'II'}])
    now=datetime(2026,1,1,12)
    monkeypatch.setattr(main,'_now',lambda:now)
    monkeypatch.setattr(main,'_asset_windows',lambda a:[WindowFeature('A',(now-timedelta(minutes=i)).isoformat(),8,8,0,40,0,2) for i in (40,30,10)])
    main.analyse_assets()
    assert not load_records('alerts')

def test_stuck_after_change_at_one_hz():
    now=datetime(2026,1,1,12)
    rows=[{'ts':(now-timedelta(seconds=i)).isoformat(),'value':4} for i in range(3601)]
    rows.append({'ts':(now-timedelta(hours=2)).isoformat(),'value':3})
    assert 'sensor_stuck' in check_sensor_health(rows,now)

def test_confirmed_lead_and_baseline():
    a=[{'asset_id':'A','type':'threshold','status':'new','raised_at':'2026-01-01T10:00:00'}, {'asset_id':'A','type':'threshold','status':'confirmed','raised_at':'2026-01-02T10:00:00'}, {'asset_id':'A','type':'anomaly','status':'confirmed','raised_at':'2026-01-01T10:00:00'}]
    r=evaluate_alerts(a,[{'asset_id':'A','failed_at':'2026-01-03T10:00:00'}],alert_type='threshold',asset_classes={'A':'II'})
    assert r['total_alerts']==2 and r['median_lead_hours_by_class']=={'II':24}
