from dataclasses import dataclass, replace
from enum import Enum
from typing import Self


class Heading(Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"


_HEADINGS = (Heading.N, Heading.E, Heading.S, Heading.W)


@dataclass(frozen=True)
class RoverState:
    x: int
    y: int
    heading: Heading

    def _turn(self, steps: int) -> Self:
        index = _HEADINGS.index(self.heading)
        return replace(self, heading=_HEADINGS[(index + steps) % len(_HEADINGS)])

    def turn_right(self) -> Self:
        return self._turn(1)

    def turn_left(self) -> Self:
        return self._turn(-1)

    def move_forward(self) -> Self:
        deltas = {
            Heading.N: (0, 1),
            Heading.E: (1, 0),
            Heading.S: (0, -1),
            Heading.W: (-1, 0),
        }
        dx, dy = deltas[self.heading]
        return replace(self, x=self.x + dx, y=self.y + dy)
