from collections import deque
from heapq import heappop, heappush

CONNECTIONS = {
    "|": {-1j, 1j},
    "-": {-1, 1},
    "F": {1j, 1},
    "7": {1j, -1},
    "L": {-1j, 1},
    "J": {-1j, -1},
}
PIECE_FOR = {frozenset(dirs): piece for piece, dirs in CONNECTIONS.items()}

UNKNOWN, CONNECTED, FORBIDDEN = 0, 1, -1


class Contradiction(Exception):
    pass


class LoopSolver:
    """Decides, for every pair of adjacent cells, whether they are linked.

    A solution links every cell to exactly two neighbors, all in one loop.
    """

    def __init__(self, board):
        self.board = board
        self.cells = [p for p, v in board.map.items() if v != "#"]
        if not self.cells:
            raise ValueError("Board has no pipe cells")
        index = {p: i for i, p in enumerate(self.cells)}

        # One edge per pair of neighbors (only look right and down).
        self.edges = []
        self.edges_of = [[] for _ in self.cells]
        for p in self.cells:
            for step in (1, 1j):
                if p + step in index:
                    edge = len(self.edges)
                    a, b = index[p], index[p + step]
                    self.edges.append((a, b, step))
                    self.edges_of[a].append(edge)
                    self.edges_of[b].append(edge)

        self.state = [UNKNOWN] * len(self.edges)
        self.links = [0] * len(self.cells)  # CONNECTED edges per cell
        self.options = [len(e) for e in self.edges_of]  # edges not FORBIDDEN
        self.parent = list(range(len(self.cells)))  # union-find of linked paths
        self.size = [1] * len(self.cells)
        self.history = []  # everything done, so it can be undone
        self.to_check = deque()  # cells whose neighbors may now be deducible
        self.candidates = []  # heap of cells worth branching on

    # Union-find

    def root(self, cell):
        while self.parent[cell] != cell:
            cell = self.parent[cell]
        return cell

    # Changing an edge (both raise Contradiction if it breaks a rule)

    def connect(self, edge):
        if self.state[edge] == CONNECTED:
            return
        a, b, _ = self.edges[edge]
        if self.state[edge] == FORBIDDEN or 2 in (self.links[a], self.links[b]):
            raise Contradiction

        root_a, root_b = self.root(a), self.root(b)
        merged = None
        if root_a != root_b:
            small, big = sorted((root_a, root_b), key=self.size.__getitem__)
            self.parent[small] = big
            self.size[big] += self.size[small]
            merged = (small, big)
        elif self.size[root_a] != len(self.cells):
            raise Contradiction  # closes a loop that leaves cells out

        self.links[a] += 1
        self.links[b] += 1
        self.record(edge, CONNECTED, merged)

    def forbid(self, edge):
        if self.state[edge] == FORBIDDEN:
            return
        a, b, _ = self.edges[edge]
        if self.state[edge] == CONNECTED or min(self.options[a], self.options[b]) <= 2:
            raise Contradiction

        self.options[a] -= 1
        self.options[b] -= 1
        self.record(edge, FORBIDDEN)

    def record(self, edge, new_state, merged=None):
        self.state[edge] = new_state
        self.history.append((edge, merged))
        for cell in self.edges[edge][:2]:
            self.to_check.append(cell)
            self.push_candidate(cell)

    def undo(self, history_length):
        while len(self.history) > history_length:
            edge, merged = self.history.pop()
            a, b, _ = self.edges[edge]
            if self.state[edge] == CONNECTED:
                self.links[a] -= 1
                self.links[b] -= 1
                if merged:
                    small, big = merged
                    self.parent[small] = small
                    self.size[big] -= self.size[small]
            else:
                self.options[a] += 1
                self.options[b] += 1
            self.state[edge] = UNKNOWN
            self.push_candidate(a)
            self.push_candidate(b)

    # Deductions

    def unknown_edges(self, cell):
        return [e for e in self.edges_of[cell] if self.state[e] == UNKNOWN]

    def propagate(self):
        """Apply the two forced rules until nothing new can be deduced."""
        while self.to_check:
            cell = self.to_check.popleft()
            if self.links[cell] == 2:  # full: the rest cannot be used
                for edge in self.unknown_edges(cell):
                    self.forbid(edge)
            elif self.options[cell] == 2:  # only two left: both are needed
                for edge in self.unknown_edges(cell):
                    self.connect(edge)

    def apply_clues(self):
        """A fixed piece connects exactly its own directions."""
        for cell, position in enumerate(self.cells):
            piece = self.board.map[position]
            if piece == ".":
                continue
            if piece not in CONNECTIONS:
                raise ValueError(f"Invalid piece: {piece!r}")
            for edge in self.edges_of[cell]:
                a, _, step = self.edges[edge]
                direction = step if cell == a else -step
                if direction in CONNECTIONS[piece]:
                    self.connect(edge)
                else:
                    self.forbid(edge)
            if self.options[cell] < 2 or any(
                d not in self.neighbor_steps(cell) for d in CONNECTIONS[piece]
            ):
                raise Contradiction  # the piece points at a wall

    def neighbor_steps(self, cell):
        return {
            step if cell == a else -step
            for a, _, step in (self.edges[e] for e in self.edges_of[cell])
        }

    # Search

    def is_undecided(self, cell):
        return self.links[cell] < 2 < self.options[cell]

    def difficulty(self, cell):
        """Number of ways left to finish the cell (lower is better to branch on)."""
        unknown = self.options[cell] - self.links[cell]
        return unknown if self.links[cell] == 1 else unknown * (unknown - 1) // 2

    def push_candidate(self, cell):
        if self.is_undecided(cell):
            heappush(self.candidates, (self.difficulty(cell), cell))

    def pick_edge(self):
        """Pick an undecided edge of the cell with the fewest choices left.

        The heap is lazy: outdated entries are only dropped when they surface.
        """
        if len(self.candidates) > 8 * len(self.cells):
            self.candidates = []
            for cell in range(len(self.cells)):
                self.push_candidate(cell)
        while self.candidates:
            score, cell = self.candidates[0]
            if self.is_undecided(cell) and score == self.difficulty(cell):
                return self.unknown_edges(cell)[0]
            heappop(self.candidates)
        return None

    def try_edge(self, action, edge):
        try:
            action(edge)
            self.propagate()
            return True
        except Contradiction:
            self.to_check.clear()
            return False

    def solve(self):
        try:
            self.apply_clues()
            self.to_check.extend(range(len(self.cells)))
            for cell in range(len(self.cells)):
                self.push_candidate(cell)
            self.propagate()
        except Contradiction:
            raise ValueError("No single-loop solution exists") from None

        guesses = []  # (history length before the guess, edge)
        while (edge := self.pick_edge()) is not None:
            guesses.append((len(self.history), edge))
            if self.try_edge(self.connect, edge):
                continue
            # The guess failed: go back to the latest guess that can be flipped.
            while True:
                if not guesses:
                    raise ValueError("No single-loop solution exists")
                history_length, edge = guesses.pop()
                self.undo(history_length)
                if self.try_edge(self.forbid, edge):
                    break

        if any(links != 2 for links in self.links):
            raise ValueError("No single-loop solution exists")
        return self.build_board()

    def build_board(self):
        directions = [set() for _ in self.cells]
        for edge, (a, b, step) in enumerate(self.edges):
            if self.state[edge] == CONNECTED:
                directions[a].add(step)
                directions[b].add(-step)

        solved = self.board.map.copy()
        for position, dirs in zip(self.cells, directions):
            solved[position] = PIECE_FOR[frozenset(dirs)]
        return type(self.board)(solved, self.board.width, self.board.height)
