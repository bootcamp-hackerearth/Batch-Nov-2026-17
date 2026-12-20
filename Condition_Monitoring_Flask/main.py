"""Sprint 1 CLI entry point. Every menu option is a separate function."""
import csv
from pathlib import Path
from app import create_app
from app.extensions import db
from app.models import Asset, Alert
from app.logic import (run_rules, confirm_alert, reject_alert, sensor_health,
                       asset_health, detection_summary, readings_for, parse_datetime)

MENU = {
    '1': 'List assets', '2': 'Read asset indicator readings', '3': 'Run condition rules',
    '4': 'List alerts', '5': 'Confirm alert and create work order',
    '6': 'Reject alert as false alarm', '7': 'Show sensor health',
    '8': 'Show detection summary', '9': 'Export alert report to CSV', '0': 'Exit'
}

def required_text(prompt):
    value = input(prompt).strip()
    if not value: raise ValueError('Input cannot be empty.')
    return value

def show_menu():
    print('\n=== MFG-CP-05 CONDITION MONITORING ===')
    for key, label in MENU.items(): print(f'{key}. {label}')

def list_assets():
    for asset in Asset.query.order_by(Asset.asset_id).all():
        print(asset.asset_id, asset.name, asset.asset_class, asset.criticality)

def read_asset_readings():
    asset_id = required_text('Asset ID: ')
    indicator = required_text('Indicator (vibration_rms/temperature/current): ')
    start = parse_datetime(required_text('From (YYYY-MM-DD HH:MM:SS): '))
    end = parse_datetime(required_text('To (YYYY-MM-DD HH:MM:SS): '))
    if start > end: raise ValueError("'From' must not be later than 'To'.")
    rows, invalid, total = readings_for(asset_id, indicator, start, end)
    for reading in rows[:20]: print(reading.reading_time, reading.value)
    print(f'Valid displayed: {min(20, len(rows))}; valid total: {len(rows)}; invalid excluded: {invalid}; total read: {total}')

def execute_rules(app):
    start = required_text('From (YYYY-MM-DD HH:MM:SS): ')
    end = required_text('To (YYYY-MM-DD HH:MM:SS): ')
    print(run_rules(start, end, app.config['TREND_FACTOR'], app.config['CONSECUTIVE_READINGS']))

def list_alerts():
    for alert in Alert.query.order_by(Alert.alert_id).all():
        print(alert.alert_id, alert.asset_id, alert.indicator, alert.alert_type, alert.status)

def confirm_open_alert():
    work_order = confirm_alert(int(required_text('Alert ID: ')))
    print(f'Work order {work_order.work_order_id}; {work_order.priority}; due {work_order.due_by}')

def mark_false_alarm():
    alert = reject_alert(int(required_text('Alert ID: ')), required_text('Reason: '))
    print('Updated:', alert.alert_id, alert.status)

def show_health(app):
    for row in sensor_health(app.config['AS_OF_TIME']): print(row)
    for row in asset_health(app.config['AS_OF_TIME']): print(row)

def show_detection():
    print(detection_summary())

def export_alerts(path='reports/alerts.csv'):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['alert_id', 'asset_id', 'indicator', 'alert_type', 'first_reading_time', 'last_reading_time', 'status'])
        for alert in Alert.query.order_by(Alert.alert_id).all():
            writer.writerow([alert.alert_id, alert.asset_id, alert.indicator, alert.alert_type,
                             alert.first_reading_time, alert.last_reading_time, alert.status])
    print('CSV exported:', path)

def main():
    app = create_app()
    actions = {
        '1': list_assets, '2': read_asset_readings,
        '3': lambda: execute_rules(app), '4': list_alerts,
        '5': confirm_open_alert, '6': mark_false_alarm,
        '7': lambda: show_health(app), '8': show_detection,
        '9': export_alerts
    }
    with app.app_context():
        while True:
            show_menu()
            choice = input('Choose an option: ').strip()
            if choice == '0':
                print('Goodbye.')
                break
            action = actions.get(choice)
            if action is None:
                print('Choose a valid menu option.')
                continue
            try:
                action()
            except (ValueError, TypeError, LookupError, RuntimeError) as exc:
                db.session.rollback()
                print('Operation failed:', exc)
            except Exception as exc:
                db.session.rollback()
                print('Unexpected error:', exc)

if __name__ == '__main__':
    main()
