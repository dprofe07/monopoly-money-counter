import dataclasses
import typing
from enum import Enum

class StatusType(Enum):
    MOVE_SKIP = "Пропуск хода"

STATUS_TYPES = [StatusType.MOVE_SKIP]

@dataclasses.dataclass
class Status:
    type: StatusType
    duration: int

    def jsonify(self):
        return {
            'type': self.type.value,
            'duration': self.duration,
        }

    @classmethod
    def from_json(cls, data: dict) -> typing.Self:
        return Status(
            StatusType(data['type']),
            data['duration'],
        )