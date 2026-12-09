from datetime import datetime
from dataclasses import dataclass, field


@dataclass(frozen=True)
class SensorReading:
    __slots__ = ("timestamp", "temperature", "vibration")

    timestamp: datetime
    temperature: float
    vibration: float

    def __post_init__(self) -> None:
        if not isinstance(self.timestamp, datetime):
            raise ValueError("数据非法")
        if not (-20 <= self.temperature <= 150):
            raise ValueError("数据非法")
        if not (0 < self.vibration < 10):
            raise ValueError("数据非法")

    @property
    def iso_zone(self) -> str:
        if self.vibration <= 1.4:
            return "A"
        elif self.vibration <= 2.8:
            return "B"
        elif self.vibration <= 4.5:
            return "C"
        else:
            return "D"

    @property
    def is_high_temp(self) -> bool:
        return self.temperature >= 75


# c = SensorReading(datetime.fromisoformat("2026-06-01 16:00:01"), 17, 7)
# print(c.is_high_temp)
# # print(c)
# print(c.iso_zone)
def iso_zone(vibration: float) -> str:
    if vibration <= 1.4:
        return "A"
    elif vibration <= 2.8:
        return "B"
    elif vibration <= 4.5:
        return "C"
    else:
        return "D"
