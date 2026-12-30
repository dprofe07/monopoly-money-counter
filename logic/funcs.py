from typing import Any


def check_error(*conds):
    assert len(conds) % 2 == 0

    for i in range(0, len(conds), 2):
        if conds[i]:
            return conds[i + 1]
    return None


def has_type(var: Any, expected: type | str) -> bool:
    if isinstance(expected, str):
        return type(var).__name__ == expected
    return isinstance(var, expected)
