from dataclasses import dataclass, replace
from enum import Enum
from typing import Self


class Heading(Enum):
    N = "N"
    E = "E"
    S = "S"
    W = "W"


@dataclass(frozen=True)
class RoverState:
    x: int
    y: int
    heading: Heading

    def turn_right(self) -> Self:
        turns = {
            Heading.N: Heading.E,
            Heading.E: Heading.S,
            Heading.S: Heading.W,
            Heading.W: Heading.N,
        }
        return replace(self, heading=turns[self.heading])

    def turn_left(self) -> Self:
        return replace(self, heading=Heading.W)

    def move_forward(self) -> Self:
        deltas = {
            Heading.N: (0, 1),
            Heading.E: (1, 0),
        }
        dx, dy = deltas[self.heading]
        return replace(self, x=self.x + dx, y=self.y + dy)
