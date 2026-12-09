from utils import get_data
from utils.graphUtils import find_middle_nodes, get_all_distances


def get_corners(graph):
    return [node for node, neighbors in graph.items() if len(neighbors) == 2]


def parse_graph(data):
    graph = {}
    for line in data.splitlines():
        left, right = line.split("-", 1)
        graph.setdefault(left, [])
        for neighbor in right.split(","):
            graph.setdefault(neighbor, [])
            if neighbor not in graph[left]:
                graph[left].append(neighbor)
            if left not in graph[neighbor]:
                graph[neighbor].append(left)
    return graph


def transform(point, rotation, reflect):
    if reflect:
        point = point.conjugate()
    return point * rotation


def get_real_position(graph, light, corner_1, corner_2, graph_width):
    light_distances = get_all_distances(graph, light)
    d1 = light_distances[corner_1]
    d2 = light_distances[corner_2]
    x = (d1 - d2 + graph_width) // 2
    y = d1 - x
    return complex(x, y)


def solve_part2(graph):
    corners = get_corners(graph)
    corner1 = corners[0]
    distances_corner_1 = get_all_distances(graph, corner1)
    corner2 = (
        corners[1]
        if distances_corner_1[corners[1]] <= distances_corner_1[corners[2]]
        else corners[2]
    )
    graph_width = distances_corner_1[corner2]

    transformations = [
        (rotation, reflect) for reflect in (False, True) for rotation in (1, 1j, -1, -1j)
    ]

    # This is the expected positions of the lights in the real coordinate system that can be found in the description of the problem
    light_1_expected_pos = 47 + 30j
    light_2_expected_pos = 29 + 59j
    light_3_expected_pos = 56 + 35j

    light_1_real_pos = get_real_position(graph, "1", corner1, corner2, graph_width)
    light_2_real_pos = get_real_position(graph, "2", corner1, corner2, graph_width)
    light_3_real_pos = get_real_position(graph, "3", corner1, corner2, graph_width)
    light_2026_real_pos = get_real_position(graph, "2026", corner1, corner2, graph_width)

    # find transformation and shift that fit for the three
    for rotation, reflect in transformations:
        shift = light_1_expected_pos - transform(light_1_real_pos, rotation, reflect)
        t_and_s_2 = transform(light_2_real_pos, rotation, reflect) + shift
        t_and_s_3 = transform(light_3_real_pos, rotation, reflect) + shift
        if t_and_s_2 == light_2_expected_pos and t_and_s_3 == light_3_expected_pos:
            return transform(light_2026_real_pos, rotation, reflect) + shift

    raise ValueError("No valid transformation found")


def solve():
    data = get_data(6)
    graph = parse_graph(data)

    part1 = find_middle_nodes(graph)[0]
    part2 = solve_part2(graph)

    return part1, part2
