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
        return replace(self, heading=Heading.E)

    def turn_left(self) -> Self:
        return replace(self, heading=Heading.W)

    def move_forward(self) -> Self:
        return replace(self, x=self.x + 1)
