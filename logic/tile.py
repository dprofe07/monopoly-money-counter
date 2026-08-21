import typing

from . import Player, Property, PropertiesGroup, Event, EventType, EventManager


class Tile:
    def __init__(self, property_or_name: Property | str=None, *, action=None):
        self.property: Property | None

        if isinstance(property_or_name, Property):
            self.property = property_or_name
            self._name = None
        elif isinstance(property_or_name, str):
            self._name = property_or_name
            self.property = None
        self._action = action
        self._has_all_color_group = False

    @property
    def rent(self):
        if self.property is None:
            return -1
        return self.property.rents[self.property.grade]

    @property
    def name(self):
        return self._name if self._name is not None else (self.property.name if self.property is not None else None)

    def can_be_bought(self):
        return self.property is not None

    def action(self, board, player: Player):
        if callable(self._action):
            self._action(board, player, board.event_manager(player))
        else:
            owner = board.owner_of_tile(self)
            if self.property is not None and owner is not None and not self.property.pawned and owner is not player:
                r = self.rent
                if self.property.group == PropertiesGroup.PUBLIC_UTILITY:
                    r = self.rent * player.last_move
                player.give_money(owner, r)
                board.event_manager(player).add_event(EventType.Payed, {'quantity': r, 'sender': player, 'receiver': owner})
                board.event_manager(owner).add_event(EventType.Payed, {'quantity': r, 'sender': player, 'receiver': owner})

    def is_gradable(self, board):
        owner = board.owner_of_tile(self)
        property_group = owner.property_group(self.property.group)
        return (
                self.property is not None and
                self.property.is_ordinary_street() and
                board.has_all_color_group(owner, self.property.group) and
                not any(it.pawned for it in property_group) and
                min(it.grade for it in property_group) >= self.property.grade and
                self.property.grade < len(self.property.rents) - 2
        )

    def maybe_grade_on_buy(self, board, player: Player, evt_mgr: EventManager):
        if self.property is None or self._has_all_color_group:
            return
        all_from_group = [p for p in player.property_group(self.property.group) if not p.pawned]

        self._has_all_color_group = board.has_all_color_group(player, self.property.group)
        if self.property.group == PropertiesGroup.RAILWAY or self.property.group == PropertiesGroup.PUBLIC_UTILITY:
            for it in all_from_group:
                it.grade = len(all_from_group) - 1
            evt_mgr.add_event(EventType.GradedPropGroup, {'group': self.property.group, 'got_grade': len(all_from_group) - 1})
        else:
            for it in all_from_group:
                it.grade = 1 if self._has_all_color_group else 0
            if self._has_all_color_group:
                evt_mgr.add_event(EventType.GotColorGroup, {'group': self.property.group})

    def jsonify(self):
        return {
            'name': self.name,
            'property': self.property.jsonify() if self.property is not None else None,
        }

    def load_from_json(self, data):
        if self.property is not None:
            self.property.load_from_json(data['property'])

