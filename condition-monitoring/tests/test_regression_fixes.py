from datetime import datetime, timedelta
import pytest
import main
from storage import save_records, load_records
from models.entities import Reading
from ingest.readings import ingest_readings
from models.train import baseline_at
from budget.false_alarms import threshold_for_asset

@pytest.mark.parametrize('choice',['0','-1','2'])
def test_invalid_order(monkeypatch,choice):
    save_records('work_orders',[{'work_order_id':'W','status':'open'}])
    monkeypatch.setattr(main,'_prompt',lambda *a: choice)
    main.update_work_order()
    assert load_records('work_orders')[0]['status']=='open'

@pytest.mark.parametrize('value',[float('nan'),float('inf'),float('-inf')])
def test_nonfinite(value):
    save_records('assets',[{'asset_id':'A','sensors':[{'sensor_id':'S','indicator':'current'}]}])
    with pytest.raises(ValueError): ingest_readings([Reading('S','A','current','2026-01-01T00:00:00',value)])
    assert not load_records('readings')

def test_budget_expiry():
    start=datetime(2026,1,1)
    alerts=[{'asset_id':'A','status':'false_alarm','raised_at':(start+timedelta(hours=i)).isoformat()} for i in range(3)]
    breach=start+timedelta(hours=2)
    assert threshold_for_asset(alerts,'A',.7,breach+timedelta(days=2))[1]==(breach+timedelta(days=7)).isoformat()
    assert threshold_for_asset(alerts,'A',.7,breach+timedelta(days=7))==(.7,None)

def test_promoted_threshold():
    stamp=datetime(2026,1,1)
    save_records('model_versions',[{'promoted':True,'activated_at':stamp.isoformat(),'threshold':.8}])
    assert baseline_at(stamp)==.8
    assert baseline_at(stamp-timedelta(seconds=1))==.7

def test_demo_and_sparse(monkeypatch):
    main.load_demo_data()
    assets=load_records('assets')
    assert len(main._asset_windows(assets[0]))==3
    main.analyse_assets()
    assert len(load_records('alerts'))==3
    main.load_demo_data()
    assert len(load_records('failures'))==1
    rows=load_records('readings')
    save_records('readings',rows[::2400])
    assert main._asset_windows(assets[0])==[]
