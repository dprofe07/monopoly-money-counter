import dataclasses
import sys
import typing
from enum import Enum

from . import Status, PropertiesGroup, check_error, has_type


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


@dataclasses.dataclass
class EventTypeField:
    name: str
    type: type | str
    required: bool = True
    nullable: bool = False


_EVENT_INFO_FIELDS = {
    EventType.Ok: [],
    EventType.Payed: [
        EventTypeField('sender', 'Player', nullable=True),
        EventTypeField('receiver', 'Player', nullable=True),
        EventTypeField('quantity', int)
    ],
    EventType.StartTileBonus: [EventTypeField('quantity', int)],
    EventType.AddedStatuses: [EventTypeField('status', Status)],
    EventType.CantMove: [],
    EventType.Error: [EventTypeField('info', str)],
    EventType.RemovedStatuses: [],
    EventType.NotEnoughMoney: [],
    EventType.Bought: [EventTypeField('prop_name', str)],
    EventType.GradedPropGroup: [EventTypeField('group', PropertiesGroup), EventTypeField('got_grade', int)],
    EventType.GradedSuccess: [],
    EventType.ErrorCantBuy: [EventTypeField('info', str)],
}


class Event:
    def __init__(self, type_: EventType, additional_info=None):
        self.type = type_
        self.additional_info = additional_info or {}
        assert self._validate()

    def has_type(self, type_: EventType):
        return type_ == self.type

    @staticmethod
    def ok():
        return Event(EventType.Ok)

    def _validate(self) -> bool:
        if self.type not in _EVENT_INFO_FIELDS:
            print(f"[PROGRAM ERROR] Event type {self.type} is not supported", file=sys.stderr)
            return False
        cnt = 0
        for expected in _EVENT_INFO_FIELDS[self.type]:
            if expected.name in self.additional_info:
                var = self.additional_info[expected.name]
                err = check_error(
                    (var is None and not expected.nullable),
                    'null value for non nullable argument',

                    (var is not None and not has_type(var, expected.type)),
                    f'invalid type (got: {type(var)}, expected: {expected.type})',
                )
                cnt += 1
            else:
                err = check_error(expected.required, 'not passed required argument')
            if err:
                print(f'{type(self.additional_info[expected.name]).__name__!r} == {expected.type!r}')
                print(
                    f"[PROGRAM ERROR] Event(type={self.type}, info={self.additional_info}) has invalid "
                    f"arg: {expected.name}, error: {err}",
                    file=sys.stderr
                )
                return False

        if len(self.additional_info.keys()) != cnt:
            print(f'[PROGRAM ERROR] got some unexpected arguments for Event(type={self.type}, info={self.additional_info})', file=sys.stderr)
            return False

        return True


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
