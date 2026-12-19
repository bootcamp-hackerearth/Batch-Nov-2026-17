def evaluate_threshold_windows(values, threshold=7.1):
    consecutive_high = 0
    for value in values:
        if value > threshold:
            consecutive_high += 1
            if consecutive_high >= 3:
                return True
        else:
            consecutive_high = 0
    return False
