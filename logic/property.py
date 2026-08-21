import enum
from dataclasses import dataclass

class PropertiesGroup(enum.Enum):
    BROWN = "Brown"
    RAILWAY = "Railway"
    SKY_BLUE = "Sky Blue"
    PURPLE = "Purple"
    PUBLIC_UTILITY = "Public Utility"
    ORANGE = "Orange"
    RED = "Red"
    YELLOW = "Yellow"
    GREEN = "Green"
    BLUE = "Blue"
    NONE = "None"


@dataclass
class Property:
    name: str
    group: PropertiesGroup
    cost: int
    rents: list[int]
    grade_cost: int = 0
    free: bool = True
    grade: int = 0
    pawned: bool = False

    def jsonify(self):
        return {
            'grade': self.grade,
            'pawned': self.pawned,
        }

    def load_from_json(self, data: dict):
        self.grade = data['grade']
        self.pawned = data['pawned']

    def is_ordinary_street(self):
        return self.group in [
            PropertiesGroup.BROWN,
            PropertiesGroup.SKY_BLUE,
            PropertiesGroup.PURPLE,
            PropertiesGroup.ORANGE,
            PropertiesGroup.RED,
            PropertiesGroup.YELLOW,
            PropertiesGroup.GREEN,
            PropertiesGroup.BLUE,
        ]

