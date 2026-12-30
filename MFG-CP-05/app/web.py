"""Sprint 3 server-rendered page shell for the MFG-CP-05 frontend."""
from flask import Blueprint, render_template

web = Blueprint("web", __name__)

@web.get("/")
def dashboard():
    return render_template("dashboard.html", page="dashboard", page_title="Overview")

@web.get("/assets")
def assets_page():
    return render_template("assets.html", page="assets", page_title="Assets")

@web.get("/alerts")
def alerts_page():
    return render_template("alerts.html", page="alerts", page_title="Alerts")

@web.get("/work-orders")
def work_orders_page():
    return render_template("work_orders.html", page="work-orders", page_title="Work orders")

@web.get("/health")
def health_page():
    return render_template("health.html", page="health", page_title="Sensor health")


@web.get("/detection-summary")
def detection_summary_page():
    return render_template("detection_summary.html", page="detection-summary", page_title="Detection Summary")
