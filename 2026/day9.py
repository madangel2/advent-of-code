from utils import get_data
from utils.loop_solver import LoopSolver
from utils.mapUtilsComplex import downMove, leftMove, parse_map, rightMove, simpleMoves, upMove

CONNECTIONS = {
    "|": {upMove, downMove},
    "-": {leftMove, rightMove},
    "F": {downMove, rightMove},
    "7": {downMove, leftMove},
    "L": {upMove, rightMove},
    "J": {upMove, leftMove},
}


def resolve_piece(board, pos, neighbors):
    invalid_neighbors = {
        upMove: {"#", "-", "L", "J"},
        downMove: {"#", "-", "F", "7"},
        leftMove: {"#", "|", "7", "J"},
        rightMove: {"#", "|", "F", "L"},
    }

    if board.get_item(pos) != ".":
        raise ValueError("Position must be '.'")

    valid_neighbors = {
        n for n in neighbors if board.get_item(n) not in invalid_neighbors.get(n - pos, set())
    }
    if len(valid_neighbors) > 2:
        valid_neighbors = {n for n in valid_neighbors if board.get_item(n) != "."}

    moves = {n - pos for n in valid_neighbors}
    possible_pieces = [piece for piece, piece_moves in CONNECTIONS.items() if moves == piece_moves]

    return possible_pieces[0] if len(possible_pieces) == 1 else None


def resolve_missing_pieces(board):
    resolved = 0
    for pos in board.get_all_positions():
        if board.get_item(pos) != ".":
            continue

        neighbors = board.get_neighbors(pos, simpleMoves)
        missing_piece = resolve_piece(board, pos, neighbors)
        if missing_piece is not None:
            board.map[pos] = missing_piece
            resolved += 1

    if resolved > 0:
        resolve_missing_pieces(board)


def get_printing_time(board):
    printing_times: dict[str, int] = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }

    total = 0
    for pos in board.get_all_positions():
        element = board.get_item(pos)
        if element not in printing_times:
            continue
        total += printing_times[element] * int(1 + pos.imag + 1000 * pos.real)

    return total


def solve():
    data = get_data(9)
    board = parse_map(data)

    resolve_missing_pieces(board)
    # Still save time by passing partially solved board to the loop solver
    fully_solved_board = LoopSolver(board).solve()

    part1 = get_printing_time(board)
    part2 = get_printing_time(fully_solved_board)

    return part1, part2
