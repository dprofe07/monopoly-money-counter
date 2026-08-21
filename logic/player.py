import typing
from typing import Self

from . import Property, PropertiesGroup, Status, StatusType, Event, EventType, EventManager


class Player:
    def __init__(self, name: str):
        self.name = name
        self._money = 15000
        self.property: list[Property] = []
        self.pawned: list[Property] = []
        self.position = 0
        self.net_worth = self.money
        self.last_move = -1
        self.statuses: list[Status] = []

    def buy(self, property_: Property):
        self.property.append(property_)
        self._money -= property_.cost


    def give_money(self, other: Self, quantity: int):
        self.money -= quantity
        other.money += quantity

    @property
    def money(self):
        return self._money

    @money.setter
    def money(self, money):
        delta = money - self.money
        self.net_worth += delta
        self._money = money

    def can_buy(self, property_: Property) -> bool:
        return self.money >= property_.cost

    def property_group(self, group: PropertiesGroup) -> list[Property]:
        return [it for it in self.property if it.group == group]

    def tick_statuses(self, evt_mgr: EventManager):
        for s in self.statuses:
            s.duration -= 1
        ln = len(self.statuses)
        self.statuses = [s for s in self.statuses if s.duration > 0]

        if ln > len(self.statuses):
            evt_mgr.add_event(EventType.RemovedStatuses)

    def add_status(self, status: Status):
        self.statuses.append(status)

    def has_status(self, status_type: StatusType) -> bool:
        return any(s.type == status_type for s in self.statuses)

    def __str__(self):
        return f"Player(name={self.name!r}, money={self.money!r})"

    def jsonify(self):
        return {
            'name': self.name,
            'money': self.money,
            'net_worth': self.net_worth,
            'position': self.position,
            'last_move': self.last_move,
            'statuses': [s.jsonify() for s in self.statuses],
            'property': [p.name for p in self.property],
        }

    @classmethod
    def from_json(cls, board, data: dict) -> typing.Self:
        res = Player(data['name'])
        res._money = data['money']
        res.net_worth = data['net_worth']
        res.position = data['position']
        res.last_move = data['last_move']
        res.statuses = [Status.from_json(st) for st in data['statuses']]
        res.property = [board.get_tile_by_name(property_name).property for property_name in data['property']]

        return res

    def recalc_net_worth(self):
        last = self.net_worth
        self.net_worth = (
                self.money +
                sum(it.cost for it in self.property if not it.pawned) +
                sum(it.grade_cost * max(it.grade - 1, 0) for it in self.property)
        )
        return self.net_worth - last