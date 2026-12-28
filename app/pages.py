"""The five web pages (Sprint 3). They hold no data: the browser fetches it from the API."""
from flask import Blueprint, redirect, render_template, url_for

pages = Blueprint("pages", __name__)


@pages.get("/")
def home():
    return redirect(url_for("pages.assets"))


@pages.get("/assets")
def assets():
    return render_template("assets.html")


@pages.get("/alerts")
def alerts():
    return render_template("alerts.html")


@pages.get("/work-orders")
def work_orders():
    return render_template("work_orders.html")


@pages.get("/sensor-health")
def sensor_health():
    return render_template("sensor_health.html")


@pages.get("/detection-summary")
def detection_summary():
    return render_template("detection_summary.html")
