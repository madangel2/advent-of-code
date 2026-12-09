from z3 import Or, Reals, RealVal, Solver, sat, unknown, unsat

from utils import get_data


class PositionSolver:
    def __init__(self, data):
        self._solver = Solver()
        self._points = {}

        for line in data.splitlines():
            match line.split():
                case []:
                    continue

                case [a, "is", "at", coordinates]:
                    x, y = self._point(a)
                    px, py = map(RealVal, coordinates.split(","))
                    self._solver.add(x == px, y == py)

                case [a, "is", displacement, "from", b]:
                    ax, ay = self._point(a)
                    bx, by = self._point(b)
                    dx, dy = map(RealVal, displacement.split(","))
                    self._solver.add(ax == bx + dx, ay == by + dy)

                case [c, "is", "between", a, "and", b]:
                    cx, cy = self._point(c)
                    ax, ay = self._point(a)
                    bx, by = self._point(b)
                    self._solver.add(
                        2 * cx == ax + bx,
                        2 * cy == ay + by,
                    )

                case _:
                    raise ValueError(f"Invalid instruction: {line}")

    def _point(self, name):
        if name not in self._points:
            self._points[name] = Reals(f"{name}_x {name}_y")
        return self._points[name]

    def solve_for(self, name):
        if name not in self._points:
            raise ValueError(f"Unknown point: {name}")

        status = self._solver.check()
        if status == unsat:
            raise ValueError("The instructions are contradictory")
        if status == unknown:
            raise RuntimeError(self._solver.reason_unknown())

        x, y = self._points[name]
        model = self._solver.model()
        px = model.eval(x, model_completion=True)
        py = model.eval(y, model_completion=True)

        # Temporarily ask whether this point could be elsewhere.
        self._solver.push()
        try:
            self._solver.add(Or(x != px, y != py))
            status = self._solver.check()

            if status == sat:
                raise ValueError(f"{name} is not uniquely determined")
            if status == unknown:
                raise RuntimeError(self._solver.reason_unknown())
        finally:
            self._solver.pop()

        return complex(float(px.as_fraction()), float(py.as_fraction()))


def solve():
    data = get_data(7)
    solver = PositionSolver(data)

    part1 = solver.solve_for("SHOVEL")
    part2 = solver.solve_for("X")

    return part1, part2
