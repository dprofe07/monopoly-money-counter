import dataclasses
import typing
from enum import Enum

class EventType(Enum):
    Ok = 0
    Payed = 1
    StartTileBonus = 2
    AddedStatuses = 3
    CantMove = 4
    Error = 5
    RemovedStatuses = 6
    NotEnoughMoney = 7
    Bought = 8
    GotColorGroup = 9
    GradedPropGroup = 10
    GradedSuccess = 11
    ErrorCantBuy = 12


class Event:
    def __init__(self, type_: EventType, additional_info=None):
        self.type = type_
        self.additional_info = additional_info or {}

    def has_type(self, type_: EventType):
        return type_ == self.type

    @staticmethod
    def ok():
        return Event(EventType.Ok)


class EventManager:
    def __init__(self):
        self._events = []

    def read_events(self):
        res = self._events[:]
        self._events.clear()
        return res

    def add_event(self, event: Event | EventType, additional_info=None):
        if isinstance(event, Event):
            self._events.append(event)
        else:
            self._events.append(Event(event, additional_info))