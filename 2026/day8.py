from math import isqrt

from utils import get_data

example = """Seed: abcde
Password start: 60
Password length: 8"""


def parse_parameters(data):
    settings = {
        key.strip(): value.strip()
        for line in data.splitlines()
        if ":" in line
        for key, _, value in [line.partition(":")]
    }

    return settings["Seed"], int(settings["Password start"]), int(settings["Password length"])


def get_substring(seed, start, length):
    if not seed:
        raise ValueError("Seed must not be empty")
    if start < 0 or length < 0:
        raise ValueError("Start and length must be non-negative")
    if len(seed) == 1:
        return seed * length

    n = len(seed)

    def char_at(pos):
        while pos >= n:
            # Iteration whose appended block contains pos
            i = (isqrt(8 * (pos - n) + 1) - 1) // 2
            block_start = n + i * (i + 1) // 2
            pos = 2 * i - (pos - block_start)
        return seed[pos]

    return "".join(char_at(pos) for pos in range(start, start + length))


def solve():
    data = get_data(8)
    seed, password_start, password_length = parse_parameters(data)

    part1 = get_substring(seed, password_start - 1, password_length)
    part2 = get_substring(seed, password_start + 100000000000000 - 1, password_length)

    return part1, part2
