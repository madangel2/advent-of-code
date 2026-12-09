from utils import get_data


def calc_distance(waypoints, color_order):
    color_order = list("roygbv")
    return sum(
        (color_order.index(b) - color_order.index(a)) % len(color_order) or len(color_order)
        for a, b in zip(waypoints, waypoints[1:])
    )


def solve():
    data = "r" + get_data(2)
    waypoints = list(data)
    color_order = list("roygbv")
    reordered_waypoints = sorted(
        waypoints, key=lambda x: ([color_order[0]] + color_order[:0:-1]).index(x)
    )

    part1 = calc_distance(waypoints, color_order)
    part2 = calc_distance(reordered_waypoints, color_order)

    return part1, part2
