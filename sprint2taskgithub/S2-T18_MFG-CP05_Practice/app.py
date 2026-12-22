from flask import Flask, request, jsonify
import sqlite3, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

DB_PATH = Path(__file__).with_name('practice.db')
app = Flask(__name__)

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn

def init_db():
    with db() as con:
        con.executescript('''
        CREATE TABLE IF NOT EXISTS asset (
            asset_id TEXT PRIMARY KEY, name TEXT NOT NULL,
            class TEXT NOT NULL CHECK(class IN ('I','II')),
            criticality TEXT NOT NULL CHECK(criticality IN ('A','B','C'))
        );
        CREATE TABLE IF NOT EXISTS alert (
            alert_id TEXT PRIMARY KEY, asset_id TEXT NOT NULL,
            type TEXT NOT NULL, indicator TEXT, raised_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'new' CHECK(status IN ('new','confirmed','false_alarm','auto_closed')),
            work_order_id TEXT, reviewed_by TEXT,
            FOREIGN KEY(asset_id) REFERENCES asset(asset_id)
        );
        CREATE TABLE IF NOT EXISTS work_order (
            work_order_id TEXT PRIMARY KEY, alert_id TEXT NOT NULL UNIQUE,
            asset_id TEXT NOT NULL, technician_note TEXT,
            due_by TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open',
            created_at TEXT NOT NULL,
            FOREIGN KEY(alert_id) REFERENCES alert(alert_id),
            FOREIGN KEY(asset_id) REFERENCES asset(asset_id)
        );
        ''')
        con.execute("INSERT OR IGNORE INTO asset VALUES ('M-101','Main Conveyor Motor','II','A')")
        con.execute("INSERT OR IGNORE INTO asset VALUES ('M-102','Cooling Pump','I','B')")
        now = datetime.now(timezone.utc).isoformat()
        con.execute("INSERT OR IGNORE INTO alert(alert_id,asset_id,type,indicator,raised_at,status) VALUES ('ALT-0001','M-101','threshold','vibration_rms',?,'new')", (now,))
        con.execute("INSERT OR IGNORE INTO alert(alert_id,asset_id,type,indicator,raised_at,status) VALUES ('ALT-0002','M-102','anomaly','temperature_mean',?,'new')", (now,))
        con.execute("INSERT OR IGNORE INTO alert(alert_id,asset_id,type,indicator,raised_at,status) VALUES ('ALT-0003','M-101','threshold','vibration_rms',?,'confirmed')", (now,))

@app.post('/api/v1/alerts/<alert_id>/confirm')
def confirm_alert(alert_id):
    payload = request.get_json(silent=True) or {}
    with db() as con:
        alert = con.execute('SELECT * FROM alert WHERE alert_id=?', (alert_id,)).fetchone()
        if alert is None:
            return jsonify({'error':'Alert not found'}), 404
        if alert['status'] != 'new':
            return jsonify({'error':'Alert is not new','status':alert['status']}), 409
        work_order_id = payload.get('work_order_id') or f"WO-{uuid.uuid4().hex[:8].upper()}"
        due_by = payload.get('due_by') or (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
        technician_note = payload.get('technician_note')
        try:
            con.execute('INSERT INTO work_order(work_order_id,alert_id,asset_id,technician_note,due_by,created_at) VALUES(?,?,?,?,?,?)',
                        (work_order_id, alert_id, alert['asset_id'], technician_note, due_by, datetime.now(timezone.utc).isoformat()))
            con.execute("UPDATE alert SET status='confirmed', work_order_id=? WHERE alert_id=?", (work_order_id, alert_id))
        except sqlite3.IntegrityError as exc:
            return jsonify({'error':str(exc)}), 409
    return jsonify({'work_order_id':work_order_id,'due_by':due_by}), 201

@app.post('/api/v1/alerts/<alert_id>/false-alarm')
def mark_false_alarm(alert_id):
    payload = request.get_json(silent=True) or {}
    with db() as con:
        alert = con.execute('SELECT * FROM alert WHERE alert_id=?', (alert_id,)).fetchone()
        if alert is None:
            return jsonify({'error':'Alert not found'}), 404
        if alert['status'] != 'new':
            return jsonify({'error':'Alert is not new','status':alert['status']}), 409
        con.execute("UPDATE alert SET status='false_alarm', reviewed_by=? WHERE alert_id=?", (payload.get('reason'), alert_id))
    return jsonify({'status':'false_alarm'}), 200

@app.get('/api/v1/alerts')
def list_alerts():
    with db() as con:
        rows = con.execute('SELECT * FROM alert ORDER BY raised_at').fetchall()
    return jsonify([dict(row) for row in rows])

@app.get('/health')
def health():
    return jsonify({'status':'ok'})

if __name__ == '__main__':
    init_db()
    app.run(host='127.0.0.1', port=5000, debug=True)
