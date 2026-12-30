import json
import os
import typing

from . import Player, Property, PropertiesGroup, Status, StatusType, Tile, EventType, EventManager, Event


class Board:
    def send_to_prison(self, player: Player, evt_mgr: EventManager):
        player.position = self.PRISON_POSITION
        st = Status(StatusType.MOVE_SKIP, 3)
        player.add_status(st)
        evt_mgr.add_event(EventType.AddedStatuses, {'status': st})

    @staticmethod
    def tax(quantity):
        def wrapper(_, player: Player, evt_mgr: EventManager):
            player.money -= quantity
            evt_mgr.add_event(EventType.Payed, {'sender': player, 'quantity': quantity, 'receiver': None})
        return wrapper

    _TILES = [
        Tile("ВПЕРЁД"),
        Tile(Property("Житная ул.", PropertiesGroup.BROWN, 600, [20, 40, 100, 300, 900, 1600, 2500], 500)),
        Tile("Общественная казна"),
        Tile(Property("Нагатинская ул.", PropertiesGroup.BROWN, 600, [40, 80, 200, 600, 1800, 3200, 4500], 500)),
        Tile("Налог 2М", action=tax(2000)),
        Tile(Property("Рижская ЖД", PropertiesGroup.RAILWAY, 2000, [250, 500, 1000, 2000])),
        Tile(Property("Варшавское шоссе", PropertiesGroup.SKY_BLUE, 1000, [60, 120, 300, 900, 2700, 4000, 5500], 500)),
        Tile("Шанс"),
        Tile(Property("Ул. Огарёва", PropertiesGroup.SKY_BLUE, 1000, [60, 120, 300, 900, 2700, 4000, 5500], 500)),
        Tile(Property("Первая Парковая ул.", PropertiesGroup.SKY_BLUE, 1000, [80, 160, 400, 1000, 3000, 4500, 6000], 500)),
        Tile("Тюрьма"),
        Tile(Property("Ул. Полянка", PropertiesGroup.PURPLE, 1400, [100, 200, 500, 1500, 4500, 6250, 7500], 1000)),
        Tile(Property("Электростанция", PropertiesGroup.PUBLIC_UTILITY, 1500, [40, 100])),
        Tile(Property("Ул. Сретенка", PropertiesGroup.PURPLE, 1400, [100, 200, 500, 1500, 4500, 6250, 7500], 1000)),
        Tile(Property("Ростовская наб.", PropertiesGroup.PURPLE, 1400, [120, 240, 600, 1800, 5000, 7000, 9000], 1000)),
        Tile(Property("Курская ЖД", PropertiesGroup.RAILWAY, 2000, [250, 500, 1000, 2000])),
        Tile(Property("Рязанский пр.", PropertiesGroup.ORANGE, 1800, [140, 280, 700, 2000, 5500, 7500, 9500], 1000)),
        Tile("Общественная казна"),
        Tile(Property("ул. Вавилова", PropertiesGroup.ORANGE, 1800, [140, 280, 700, 2000, 5500, 7500, 9500], 1000)),
        Tile(Property("Рублевское ш.", PropertiesGroup.ORANGE, 2000, [160, 320, 800, 2200, 6000, 8000, 10000], 1000)),
        Tile("Бесплатная стоянка"),
        Tile(Property("ул. Тверская", PropertiesGroup.RED, 2200, [180, 360, 900, 2500, 7000, 8750, 10500], 1500)),
        Tile("Шанс"),
        Tile(Property("Большая Дмитровка ул.", PropertiesGroup.RED, 2200, [180, 360, 900, 2500, 7000, 8750, 10500], 1500)),
        Tile(Property("Площадь Маяковского", PropertiesGroup.RED, 2400, [200, 400, 1000, 3000, 7500, 9250, 11000], 1500)),
        Tile(Property("Казанская ЖД", PropertiesGroup.RAILWAY, 2000, [250, 500, 1000, 2000])),
        Tile(Property("ул. Грузинский вал", PropertiesGroup.YELLOW, 2600, [220, 440, 1100, 3300, 8000, 9750, 11500], 1500)),
        Tile(Property("Новинский бул.", PropertiesGroup.YELLOW, 2600, [220, 440, 1100, 3300, 8000, 9750, 11500], 1500)),
        Tile(Property("Водопровод", PropertiesGroup.PUBLIC_UTILITY, 1500, [40, 100])),
        Tile(Property("Смоленская пл.", PropertiesGroup.YELLOW, 2800, [240, 480, 1200, 3600, 8500, 10250, 12000], 1500)),
        Tile("Иди в тюрьму!", action=send_to_prison),
        Tile(Property("ул. Щусева", PropertiesGroup.GREEN, 3000, [260, 520, 1300, 3900, 9000, 11000, 12750], 2000)),
        Tile(Property("Гоголевский бульвар", PropertiesGroup.GREEN, 3000, [260, 520, 1300, 3900, 9000, 11000, 12750], 2000)),
        Tile("Общественная казна"),
        Tile(Property("Кутузовский пр.", PropertiesGroup.GREEN, 3200, [280, 560, 1500, 4500, 10000, 12000, 14000], 2000)),
        Tile(Property("Ленинградская ЖД", PropertiesGroup.RAILWAY, 2000, [250, 500, 1000, 2000])),
        Tile("Шанс"),
        Tile(Property("ул. Малая Бронная", PropertiesGroup.BLUE, 3500, [350, 700, 1750, 5000, 11000, 13000, 15000], 2000)),
        Tile("Налог 1М", action=tax(1000)),
        Tile(Property("ул. Арбат", PropertiesGroup.BLUE, 4000, [500, 1000, 2000, 6000, 14000, 17000, 20000], 2000)),
    ]
    TILE_COUNT = 40
    PRISON_POSITION = 10
    START_TILE_BONUS = 2000
    MAYBE_GOTO_TILE_INDEX = [
        0, 5, 10, 11, 12, 15, 24, 25, 28, 30, 35, 39
    ]

    def __init__(self, player_count: int, player_names: list[str] | None = None):
        assert len(self._TILES) == self.TILE_COUNT
        assert self._TILES[self.PRISON_POSITION].name == "Тюрьма"
        assert player_names is None or len(player_names) == player_count and len(player_names) == len(set(player_names))

        self._players: list[Player] = [Player(name) for name in (player_names or [f'#{i + 1}' for i in range(player_count)])]
        self._tiles: list[Tile] = Board._TILES[:]
        self._tiles_by_name: dict[str, Tile] = {
            it.name: it for it in self._tiles
        }
        self._current_player: int = 0
        self._owners: dict[str, Player] = {}
        self._event_managers = [EventManager() for _ in range(player_count)]

    @property
    def event_manager_current_player(self) -> EventManager:
        return self._event_managers[self._current_player]

    def event_manager(self, player: Player) -> EventManager:
        return self._event_managers[self._players.index(player)]

    def read_events_current_player(self) -> list[Event]:
        return self.event_manager_current_player.read_events()

    def _add_event_current_player(self, *args):
        self.event_manager_current_player.add_event(*args)

    @property
    def current_player(self) -> Player:
        return self._players[self._current_player]

    def current_tile(self, player) -> Tile:
        return self._tiles[player.position]

    @property
    def playing_current_tile(self):
        return self.current_tile(self.current_player)

    def change_player(self):
        self._current_player = (self._current_player + 1) % len(self._players)
        self.current_player.tick_statuses(self.event_manager_current_player)

    def playing_can_move(self) -> bool:
        return not self.current_player.has_status(StatusType.MOVE_SKIP)

    def move(self, player: Player, delta: int):
        if delta <= 0:
            self._add_event_current_player(EventType.Error, {'info': 'перемещение должно быть больше 0'})
            return
        if not self.playing_can_move():
            self._add_event_current_player(EventType.CantMove)
            return

        if player.position + delta >= self.TILE_COUNT:
            player.money += self.START_TILE_BONUS
            self._add_event_current_player(EventType.StartTileBonus, {'quantity': self.START_TILE_BONUS})

        player.position = (player.position + delta) % self.TILE_COUNT
        player.last_move = delta

        self.interact(player)

    def interact(self, player):
        self.playing_current_tile.action(self, player)


    def buy(self, player: Player):
        tile = self.current_tile(player)
        if self.can_buy(player, tile):
            player.buy(tile.property)
            self._owners[tile.name] = player

            tile.maybe_grade_on_buy(self, player, self.event_manager_current_player)
            self.event_manager(player).add_event(EventType.Bought, {'prop_name': tile.property.name})
            return True
        self.event_manager(player).add_event(EventType.ErrorCantBuy, {'info': "нельзя купить"})
        return False

    def can_buy(self, player: Player, tile: Tile) -> bool:
        return tile.can_be_bought() and tile.name not in self._owners and player.can_buy(tile.property)

    def player(self, number) -> Player | None:
        if number < 0 or number > len(self._players):
            return None
        return self._players[number]

    def tile(self, number: int) -> Tile | None:
        if number < 0 or number > len(self._tiles):
            return None
        return self._tiles[number]

    def pass_property(self, from_: Player, to: Player, property_: Property):
        if self._owners[property_.name] is not from_:
            return

        from_.property.remove(property_)
        from_.net_worth -= property_.cost

        to.property.append(property_)
        to.net_worth += property_.cost

        self._owners[property_.name] = to
        self.get_tile_by_name(property_.name).maybe_grade_on_buy(self, to, self.event_manager(to))

    def has_all_color_group(self, player: Player, group: PropertiesGroup) -> bool:
        gr = [p for p in player.property_group(group) if not p.pawned]
        return len(gr) == len([it for it in self._tiles if it.property is not None and it.property.group == group])

    def owner_of_tile(self, tile: Tile) -> Player | None:
        if tile.property is None:
            return None
        return self._owners.get(tile.property.name)

    def get_tile_by_name(self, name) -> Tile:
        return self._tiles_by_name[name]

    def pawn_property(self, property_: Property):
        player = self.owner_of_tile(self.get_tile_by_name(property_.name))
        if not self.can_pawn(property_, player):
            self.event_manager(player).add_event(EventType.Error, {'info': 'can\'t pawn prop'})
            return
        property_.pawned = True
        player.money += round(property_.cost / 2)
        player.net_worth -= property_.cost
        self.get_tile_by_name(property_.name).maybe_grade_on_buy(self, player, self.event_manager(player))

    def unpawn_property(self, property_: Property):
        if not property_.pawned:
            return
        player = self.owner_of_tile(self.get_tile_by_name(property_.name))
        property_.pawned = False
        player.money -= round(property_.cost * 1.1 / 2)
        player.net_worth += property_.cost
        self.get_tile_by_name(property_.name).maybe_grade_on_buy(self, player, self.event_manager(player))


    def can_pawn(self, property_, player):
        return (
                not property_.pawned and
                (
                        not property_.is_ordinary_street() or
                        all(it.grade <= 1 for it in player.property_group(property_.group))
                )
        )

    # ---

    def grade_property(self, property_: Property):
        player = self.owner_of_tile(self.get_tile_by_name(property_.name))
        if not self.get_tile_by_name(property_.name).is_gradable(self):
            return
        property_.grade += 1
        player.money -= property_.grade_cost
        player.net_worth += property_.grade_cost
        self.event_manager(player).add_event(EventType.GradedSuccess)

    def save(self, filename, *, force=False) -> bool:
        path = filename
        if os.path.exists(path) and not force:
            return False
        try:
            with open(path, 'w') as f:
                json.dump(self.jsonify(), f)
        except OSError:
            print("Некорректное имя файла")
            return False
        return True

    @classmethod
    def load(cls, filename) -> typing.Self | None:
        if not os.path.exists(filename):
            return None

        with open(filename) as f:
            return cls.from_json(json.load(f))

    @classmethod
    def from_json(cls, data: dict) -> typing.Self:
        res = Board(0)
        res._players = [Player.from_json(res, player_data) for player_data in data['players']]
        res._event_managers = [EventManager() for _ in range(len(res._players))]

        res._current_player = data['current_player']
        res._owners = {pn: res._players[ow_num] for pn, ow_num in data['owners'].items()}
        for i in range(cls.TILE_COUNT):
            res.tile(i).load_from_json(data['tiles'][i])
        return res

    def jsonify(self):
        return {
            'players': [pl.jsonify() for pl in self._players],
            'owners': {pr: self._players.index(ow) for pr, ow in self._owners.items()},
            'current_player': self._current_player,
            'tiles': [t.jsonify() for t in self._tiles]
        }
