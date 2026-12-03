
from math import isfinite

from models.entities import Sensor


def is_reading_valid(value: float, sensor: Sensor) -> bool:
    """
    Validate a sensor reading according to F-01.

    Vibration RMS: 0 to 100 mm/s
    Temperature: -20 to 150 degrees Celsius
    Current: no physical range specified in the BRD.
    """

    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False

    if not isfinite(value):
        return False

    if sensor.indicator == "vibration_rms":
        return 0 <= value <= 100

    if sensor.indicator == "temperature":
        return -20 <= value <= 150

    if sensor.indicator == "current":
        return True

    return False
