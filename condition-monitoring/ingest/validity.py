def is_valid_reading(indicator, value):
    if indicator == "vibration_rms":
        return 0 <= value <= 100

    if indicator == "temperature":
        return -20 <= value <= 150

    if indicator == "current":
        return True

    raise ValueError(f"Unsupported indicator: {indicator}")
