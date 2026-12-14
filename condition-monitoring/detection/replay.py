"""Chronological condition detection and 24-hour recovery."""
from datetime import datetime, timedelta
from uuid import uuid4
from detection.thresholds import threshold_conditions
from detection.anomaly import calculate_anomaly_score


def replay(features, asset, alerts, threshold_at):
    aid = asset['asset_id']
    runs = dict.fromkeys(('vibration_rms','temperature','anomaly_score'), 0)
    normal = dict.fromkeys(runs)
    recovered_at = dict.fromkeys(runs)   # when the indicator last completed 24 h of normal
    previous = None
    for feature in sorted(features, key=lambda f: f.window_end):
        stamp = datetime.fromisoformat(feature.window_end)
        if previous is not None and stamp-previous != timedelta(minutes=10):
            runs = dict.fromkeys(runs, 0)
            normal = dict.fromkeys(runs)
        previous = stamp
        limit = threshold_at(stamp)
        conditions = threshold_conditions(feature, asset['class'])
        score = calculate_anomaly_score(feature, asset['class'])
        for indicator in runs:
            abnormal = score >= limit if indicator == 'anomaly_score' else indicator in conditions
            runs[indicator] = runs[indicator]+1 if abnormal else 0
            normal[indicator] = None if abnormal else (normal[indicator] or stamp)
            if normal[indicator] is not None and stamp-normal[indicator] >= timedelta(hours=24):
                recovered_at[indicator] = stamp
            
            alert_type = (
                "anomaly" 
                if indicator == "anomaly_score" 
                else "threshold"
            )
            
            relevant = [
                a for a in alerts
                if a["asset_id"] == aid
                and a.get("indicator") == indicator
                and a.get("type") == alert_type
                and datetime.fromisoformat(a["raised_at"]) <= stamp
            ]
            
            for a in relevant:
                if a['status']=='new' and normal[indicator] is not None and stamp-max(normal[indicator],datetime.fromisoformat(a['raised_at'])) >= timedelta(hours=24):
                    a.update(status='auto_closed',closed_at=stamp.isoformat())
            def open_at(a):
                if a['status'] == 'new': return True
                if a['status'] == 'confirmed':
                    # A confirmed alert (work order raised) blocks duplicates only until
                    # the indicator has been normal for 24 hours; after that a new
                    # fault on the same indicator must be able to raise a new alert.
                    recovered = recovered_at[indicator]
                    return not (recovered is not None and recovered > datetime.fromisoformat(a['raised_at']))
                end = a.get('closed_at') or a.get('reviewed_at')
                return end is not None and datetime.fromisoformat(end)>stamp
            if runs[indicator]>=3 and not any(open_at(a) or a['raised_at']==feature.window_end for a in relevant):
                alerts.append(dict(alert_id=str(uuid4()),asset_id=aid,indicator=indicator,type='anomaly' if indicator=='anomaly_score' else 'threshold',raised_at=feature.window_end,status='new',work_order_id=None,threshold_used=limit))
    return alerts
