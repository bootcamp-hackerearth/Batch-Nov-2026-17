"""Small factory so every detector builds alerts the same way."""
from timeutils import to_datetime
from models.entities import Alert


def new_alert(asset_id, alert_type, indicator, raised_at):
    """alert_type: threshold | anomaly | sensor_silent | sensor_stuck."""
    moment = to_datetime(raised_at)
    stamp = moment.strftime("%Y%m%d%H%M%S")
    alert_id = f"ALT-{asset_id}-{alert_type}-{indicator}-{stamp}"
    return Alert(alert_id, asset_id, alert_type, indicator, moment.isoformat())
