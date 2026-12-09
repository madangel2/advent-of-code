import math
from collections import Counter

from utils import get_data


def solve():
    data = get_data(1)
    ids = data.splitlines()
    id_counts = Counter(ids)

    part1 = math.prod(int(id) for id, _ in id_counts.most_common(3))
    part2 = math.prod(int(id) for id, _ in sorted(id_counts.items(), key=lambda item: item[1])[:3])

    return part1, part2
