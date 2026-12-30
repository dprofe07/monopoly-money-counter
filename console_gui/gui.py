import os
import pprint
from datetime import datetime

from click import getchar

from logic import Board, Player, Tile, Status, EventType, EventManager
from .funcs import GuiFunctions


class ConsoleGui:

    def __init__(self):
        self._next_screen_msg: list[str] = []
        self.board: Board | None = None
        self.event_manager = EventManager()
    def start(self):
        pl_count = GuiFunctions.read_pos_int("Сколько игроков (0 for load): ", inf_retry=True)
        if pl_count == 0:
            filename = GuiFunctions.choose_file()
            self.board = Board.load(filename)
            if self.board is None:
                exit(1)
        else:
            names = [input(f"Имя игрока #{i + 1}: ") or f"#{i + 1}" for i in range(pl_count)]
            self.board = Board(pl_count, names)

    def mainloop(self):
        while True:
            try:
                self.clear()
                self.handle_events()
                self.draw()
                self.ask_user()
            except BaseException:
                self.recover()

    def clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def draw(self):
        for msg in self._next_screen_msg:
            print(msg)
        self._next_screen_msg.clear()
        self.display_player(self.board.current_player)
        self.display_tile(self.board.playing_current_tile)
        self.display_statuses(self.board.current_player.statuses)

    def display_player(self, player: Player):
        print(f'Играет {player.name}, денег: {player.money}, нетворс: {player.net_worth}')

    def display_tile(self, tile: Tile):
        tile_owner = self.board.owner_of_tile(tile)
        additional_info = ''
        if tile.property is not None:
            if tile_owner is None:
                additional_info = f' [{tile.property.cost}]'
            else:
                additional_info = (
                    f", владелец: {tile_owner.name},"
                    f" рента: {tile.rent} "
                    f"{'(заложено)' if tile.property.pawned else ''}"
                )
        print(f'Клетка: {tile.name}{additional_info}')

    def display_statuses(self, statuses):
        if statuses:
            print(f'Статусы [{len(statuses)}]: {", ".join(s.type.value + " (" + str(s.duration) + ")" for s in statuses)}')

    def ask_user(self):
        c = getchar()

        action = self._ACTIONS.get(c)
        if action is None:
            print('Unsupported command')
            print("""\
commands:
[b]uy
[m]ove
[n]ext player
[p]ay
[e]arn
[l]ose (money)
[t]ransfer property
pa[w]n property
[u]npawn property
[g]rade property

[/] command:
    tp - teleport
    q - exit
    pl - show player
    save - save game
    gc, grade-cur - grade current tile to any lvl
    rs, rm-status - remove player's status
    as, add-status - add player's status
    r3 - move 3 step back
    int - interract
    prop - show property
    recalc - recalc net worth if you think it's incorrect
    """)
            input('Press enter to continue')
        else:
            # noinspection PyArgumentList
            action(self)

    def next_player(self):
        self.board.change_player()

    def buy(self):
        if self.board.can_buy(self.board.current_player, self.board.playing_current_tile):
            self.add_next_screen_message("Куплено!")
            ok = self.board.buy(self.board.current_player)
            if not ok:
                self.add_next_screen_message('Что-то не так.. (1)')
        else:
            self.add_next_screen_message("Не купить")

    @GuiFunctions.pre_cond(lambda self: self.board.playing_can_move(), lambda self: self.add_next_screen_message('Can\'t move'))
    @GuiFunctions.request_number("number", 'Dice: ')
    def move(self, number):
        self.board.move(self.board.current_player, number)

    @GuiFunctions.request_param("target_player")
    @GuiFunctions.request_param("money")
    def pay(self, target_player, money):
        self.board.current_player.give_money(target_player, money)

    @GuiFunctions.request_param("money")
    def earn_money(self, money):
        self.board.current_player.money += money

    @GuiFunctions.request_param("money")
    def lose_money(self, money):
        self.board.current_player.money -= money

    @GuiFunctions.pre_cond(lambda self: bool(self.board.current_player.property), lambda self: self.add_next_screen_message("У вас нет собственности"))
    @GuiFunctions.request_param("target_player")
    @GuiFunctions.request_param("property_")
    def transfer_property(self, target_player, property_):
        self.board.pass_property(self.board.current_player, target_player, property_)

    @GuiFunctions.pre_cond(lambda self: bool(self.board.current_player.property), lambda self: self.add_next_screen_message("У вас нет собственности"))
    @GuiFunctions.request_param("property_")
    def pawn_property(self, property_):
        self.board.pawn_property(property_)

    @GuiFunctions.pre_cond(lambda self: bool([it for it in self.board.current_player.property if it.pawned]), lambda self: self.add_next_screen_message("У вас нет заложенной собственности"))
    @GuiFunctions.request_param("pawned_property")
    def unpawn_property(self, property_):
        self.board.unpawn_property(property_)

    @GuiFunctions.pre_cond(lambda self: bool([it for it in self.board.current_player.property if self.board.get_tile_by_name(it.name).is_gradable(self.board)]),lambda self: self.add_next_screen_message("У вас улучшаемой нет собственности"))
    @GuiFunctions.request_param("gradable_property")
    def grade_property(self, property_):
        self.board.grade_property(property_)

    def cmd_show_player(self):
        pprint.pprint(self.board.current_player.jsonify())
        input('Enter to continue...')


    def add_next_screen_message(self, message):
        self._next_screen_msg.append(message)

    def run_command(self):
        cmd = input("Command: ")
        fn = self._COMMANDS.get(cmd)

        if fn is None:
            self.add_next_screen_message("Команда не найдена")
        else:
            # noinspection PyTypeChecker
            fn(self)

    def raise_exp(self):
        raise ValueError("Oh nooooo")

    _ACTIONS = {
        'b': buy,
        'm': move,
        'n': next_player,
        'p': pay,
        'e': earn_money,
        'l': lose_money,
        't': transfer_property,
        'w': pawn_property,
        'u': unpawn_property,
        'g': grade_property,
        '/': run_command,
        'r': raise_exp,
    }

    @GuiFunctions.request_number("new_pos", f"Tp to [1 - {Board.TILE_COUNT}]: ", lambda np: 1 <= np <= Board.TILE_COUNT)
    def cmd_tp(self, new_pos):
        self.board.current_player.position = new_pos - 1


    def cmd_gt(self):
        prop = GuiFunctions.select_one(self.board.MAYBE_GOTO_TILE_INDEX, 'Select tile', True, lambda x: self.board.tile(x).name)
        if prop is None:return
        self.board.current_player.position = prop

    def ask_and_exit(self):
        need_save = GuiFunctions.ask_yes_no('Сохранить игру?')
        if need_save:
            self.cmd_save_game()
        exit(0)

    def cmd_save_game(self):
        filename = input("Имя файла: ") or self.default_filename() + ".mnpctr"
        saved = self.board.save(filename)
        if not saved:
            force = GuiFunctions.ask_yes_no('Файл существует. Перезаписать?')
            if force:
                self.board.save(filename, force=True)
            else:
                self.add_next_screen_message("Игра не сохранена!")

    @GuiFunctions.pre_cond(lambda self: self.board.playing_current_tile.property is not None)
    @GuiFunctions.request_number('res_grade', f'Res grade: ')
    def cmd_grade_current_tile(self, res_grade):
        if res_grade >= len(self.board.playing_current_tile.property.rents):
            self.add_next_screen_message(f"To big grade, max = {len(self.board.playing_current_tile.property.rents) - 1}")
            return
        self.board.playing_current_tile.property.grade = res_grade


    @GuiFunctions.pre_cond(lambda self: bool(self.board.current_player.statuses))
    @GuiFunctions.request_param("status")
    def cmd_rm_player_status(self, status):
        self.board.current_player.statuses.remove(status)

    @GuiFunctions.request_param("status_type")
    @GuiFunctions.request_number("duration", "Duration")
    def cmd_add_player_status(self, status_type, duration):
        self.board.current_player.statuses.append(Status(status_type, duration))

    def cmd_get_3_step_back(self):
        self.board.current_player.position -= 3
        self.cmd_interact()

    def cmd_interact(self):
        self.board.interact(self.board.current_player)

    def cmd_show_property(self):
        self.add_next_screen_message(', '.join(it.name for it in self.board.current_player.property))

    def cmd_recalc_net_worth(self):
        delta = self.board.current_player.recalc_net_worth()
        self.add_next_screen_message(f'Пересчитано. Изменение: {delta}')

    _COMMANDS = {
        'q': ask_and_exit,
        'pl': cmd_show_player,
        'tp': cmd_tp,
        'gt': cmd_gt,
        'save': cmd_save_game,
        'gc': cmd_grade_current_tile,
        'grade-cur': cmd_grade_current_tile,
        'rs': cmd_rm_player_status,
        'rm-status': cmd_rm_player_status,
        'as': cmd_add_player_status,
        'add-status': cmd_add_player_status,
        'r3': cmd_get_3_step_back,
        'int': cmd_interact,
        'prop': cmd_show_property,
        'recalc': cmd_recalc_net_worth,
    }

    def handle_events(self):
        for evt in self.board.event_manager_current_player.read_events():
            data = evt.additional_info
            match evt.type:
                case EventType.Payed:
                    sender_name = GuiFunctions.display_player_name(self.board.current_player, evt.additional_info.get('sender'))
                    rec_name = GuiFunctions.display_player_name(self.board.current_player, evt.additional_info.get('receiver'))
                    self.add_next_screen_message(f"Оплата: {evt.additional_info['quantity']} [{sender_name} -> {rec_name}]")
                case EventType.StartTileBonus:
                    self.add_next_screen_message(f"Вы получили бонус за круг {data['quantity']}")
                case EventType.Bought:
                    self.add_next_screen_message(f'Куплено: {data["prop_name"]}')
                case EventType.GotColorGroup:
                    self.add_next_screen_message(f'Собрана цветовая группа! ({GuiFunctions.russificate(data['group'])})')
                case EventType.NotEnoughMoney:
                    self.add_next_screen_message('Недостаточно денег')
                case EventType.AddedStatuses:
                    st = data['status']
                    self.add_next_screen_message(
                        f'Получен статус: {GuiFunctions.russificate(st.type)} на {st.duration} х.'
                    )
                case EventType.CantMove:
                    self.add_next_screen_message('Вы не можете ходить')
                case EventType.ErrorCantBuy:
                    self.add_next_screen_message('Покупка невозможна')
                case EventType.GradedPropGroup:
                    self.add_next_screen_message(f'Улучшена группа: {GuiFunctions.russificate(data["group"])} до ур. {data["got_grade"] + 1}')
                case EventType.RemovedStatuses:
                    self.add_next_screen_message('Статус истёк')
                case EventType.Error:
                    self.add_next_screen_message(f'Ошибка: {data["info"]}')
                case EventType.GradedSuccess:
                    self.add_next_screen_message(f'Собственность успешно улучшена')
                case EventType.Ok:
                    self.add_next_screen_message(f'Ок. (что бы это не значило)')

    def recover(self):
        print('Во время работы произошла ошибка')
        do = GuiFunctions.select_one_index(['Сохранить и выйти', 'Не сохранять и выйти', 'Сохранить и продолжить [не рекомендуется]'], 'Сохранить игру чтобы иметь возможность продолжить?')
        match do:
            case 0:
                self.cmd_save_game()
                raise
            case 1:
                raise
            case 2:
                self.cmd_save_game()
            # here returns into mainloop

    def default_filename(self) -> str:
        n = datetime.now()
        return f'{";".join(it.name for it in self.board._players)} -- {n.__format__('%Y-%m-%d %H-%M-%S')}'







