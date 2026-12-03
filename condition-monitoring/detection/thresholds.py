from abc import ABC, abstractmethod

from config import (
    VIB_LIMIT_CLASS_I,
    VIB_LIMIT_CLASS_II,
    TEMP_LIMIT_C
)

from features.windows import demonstrate_window_features


class ThresholdRule(ABC):
    def __init__(self, limit):
        self._limit = limit

    @property
    def limit(self):
        return self._limit

    @abstractmethod
    def indicator(self):
        pass

    def should_raise_alert(self, window_values):
        if len(window_values) < 3:
            return False

        recent_values = window_values[-3:]

        return all(
            value is not None and value > self.limit
            for value in recent_values
        )


class ClassIVibrationRule(ThresholdRule):
    def __init__(self):
        super().__init__(VIB_LIMIT_CLASS_I)

    def indicator(self):
        return "Class I vibration"


class ClassIIVibrationRule(ThresholdRule):
    def __init__(self):
        super().__init__(VIB_LIMIT_CLASS_II)

    def indicator(self):
        return "Class II vibration"


class TemperatureRule(ThresholdRule):
    def __init__(self):
        super().__init__(TEMP_LIMIT_C)

    def indicator(self):
        return "Temperature"


def demonstrate_thresholds():
    print("\nTHRESHOLD RULES")

    rules = [
        ClassIVibrationRule(),
        ClassIIVibrationRule(),
        TemperatureRule()
    ]

    window_values = [
        [4.6, 4.8, 5.0],
        [7.2, 7.3, 7.4],
        [86.0, 87.0, 88.0]
    ]

    for rule, values in zip(rules, window_values):
        print(f"\nIndicator: {rule.indicator()}")
        print(f"Threshold: {rule.limit}")
        print(f"Window values: {values}")
        print(f"Raise alert: {rule.should_raise_alert(values)}")

    print("\nPERSISTENCE CHECK")

    rule = ClassIIVibrationRule()
    values = [7.2, 7.2, 6.0]

    print("Window values:", values)
    print("Raise alert:", rule.should_raise_alert(values))


def demonstrate_oop():

    demonstrate_window_features()
    demonstrate_thresholds()


if __name__ == "__main__":
    demonstrate_oop()
