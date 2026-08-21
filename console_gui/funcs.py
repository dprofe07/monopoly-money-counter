import functools
import os

from logic import STATUS_TYPES, PropertiesGroup, Player, StatusType


class GuiFunctions:
    @staticmethod
    def choose_file():
        cwd = os.getcwd()
        while True:
            print(cwd)
            files = ['..'] + [fn for fn in os.listdir(cwd) if
                              fn.endswith('.mnpctr') or os.path.isdir(os.path.join(cwd, fn))]
            file = GuiFunctions.select_one([f + ("/" if os.path.isdir(f) else "") for f in files])
            file_path = os.path.join(cwd, file)
            if os.path.isdir(file_path):
                cwd = str(file_path)
            else:
                return file_path

    @staticmethod
    def read_pos_int(prompt: str, *, inf_retry=False, predicate: callable = lambda x: True) -> int | None:
        while True:
            res = input(prompt)
            if res.isdigit() and predicate(int(res)):
                return int(res)
            elif not inf_retry:
                return None

    @staticmethod
    def select_one(variants: list, prompt: str = "Your choice", cancelable: bool = False, display_fn=lambda x: x):
        index = GuiFunctions.select_one_index(variants, prompt, cancelable, display_fn)
        if index is None:
            return index
        return variants[index]

    @staticmethod
    def select_one_index(variants: list, prompt: str = "Your choice", cancelable: bool = False,
                         display_fn=lambda x: x) -> int | None:
        for i, var in enumerate(variants):
            print(f'{i + 1}. {display_fn(var)}')
        option = GuiFunctions.read_pos_int(
            f"{prompt} (1 - {len(variants)}{', 0 for cancel' if cancelable else ''}): ",
            inf_retry=True,
            predicate=lambda x: (0 < x <= len(variants) or x == 0 and cancelable)
        ) - 1
        if option == -1:
            return None
        return option

    @staticmethod
    def pre_cond(condition, otherwise=lambda x: x):
        def decor(fn):
            @functools.wraps(fn)
            def wrapper(self, *args, **kwargs):
                if condition(self):
                    fn(self, *args, **kwargs)
                else:
                    otherwise(self)

            return wrapper

        return decor

    @staticmethod
    def _request_param(param_name, fn_getter):
        def decor(fn):
            @functools.wraps(fn)
            def wrapper(self, *args, **kwargs):
                param = fn_getter(self)
                if param is not None:
                    kwargs[param_name] = param
                    fn(self, *args, **kwargs)

            return wrapper

        return decor

    @staticmethod
    def request_number(param_name, prompt, predicate=lambda x: True):
        def decor(fn):
            @functools.wraps(fn)
            def wrapper(self, *args, **kwargs):
                param =  GuiFunctions.read_pos_int(prompt, predicate=predicate)
                if param is None:
                    return
                kwargs[param_name] = param
                fn(self, *args, **kwargs)
            return wrapper
        return decor

    _PARAM_REQUESTORS = {
        'target_player': _request_param(
            "target_player",
            lambda self: GuiFunctions.select_one(
                self.board._players,
                "Target player", True,
                lambda p: p.name
            )
        ),
        'property_': _request_param(
            "property_",
            lambda self: GuiFunctions.select_one(
                self.board.current_player.property,
                "Property", True,
                lambda p: p.name
            )
        ),
        'pawned_property': _request_param(
            "property_",
            lambda self: GuiFunctions.select_one(
                [it for it in self.board.current_player.property if it.pawned],
                "Property", True,
                lambda p: p.name
            )
        ),
        'gradable_property': _request_param(
            "property_",
            lambda self: GuiFunctions.select_one(
                [it for it in self.board.current_player.property if self.board.get_tile_by_name(it.name).is_gradable(self.board)],
                "Property", True,
                lambda p: p.name
            )
        ),
        'money': _request_param("money", lambda _: GuiFunctions.read_pos_int('Money: ')),
        'status': _request_param(
            "status",
            lambda self: GuiFunctions.select_one(
                self.board.current_player.statuses,
                "Status", True,
                lambda s: s.type.name
            )
        ),
        'status_type': _request_param(
            "status_type",
            lambda self: GuiFunctions.select_one(STATUS_TYPES,"Status type", True, lambda s: s.name)
        )
    }

    @staticmethod
    def request_param(param_name):
        return GuiFunctions._PARAM_REQUESTORS[param_name]

    @staticmethod
    def ask_yes_no(prompt: str, default: bool=False) -> bool:
        yn = "[Y/n]" if default else "[y/N]"
        while True:
            res = input(prompt + " " + yn)
            if res.lower() in ('y', 'yes'):
                return True
            elif res.lower() in ('n', 'no'):
                return False
            elif not res:
                return default
            print('Только буква `y` или `n`')

    _TRANSLATOR = {
        'ru': {
            PropertiesGroup.PURPLE: 'фиолетовый',
            PropertiesGroup.BROWN: "коричневый",
            PropertiesGroup.RAILWAY: "железная дорога",
            PropertiesGroup.SKY_BLUE: "голубой",
            PropertiesGroup.PUBLIC_UTILITY: "общественное предприятие",
            PropertiesGroup.ORANGE: "оранжевый",
            PropertiesGroup.RED: "красный",
            PropertiesGroup.YELLOW: "жёлтый",
            PropertiesGroup.GREEN: "зелёный",
            PropertiesGroup.BLUE: "синий",
            PropertiesGroup.NONE: "???",
            'you': 'Вы',
            'bank': 'банк',
            StatusType.MOVE_SKIP: "пропуск хода",
        }
    }
    @staticmethod
    def russificate(data):
        return GuiFunctions._TRANSLATOR['ru'].get(data, '<?>')

    @classmethod
    def display_player_name(cls, for_player: Player, player: Player | None) -> str:
        if for_player is player:
            return cls._TRANSLATOR['ru']['you']
        elif player is None:
            return cls._TRANSLATOR['ru']['bank']
        else:
            return player.name


