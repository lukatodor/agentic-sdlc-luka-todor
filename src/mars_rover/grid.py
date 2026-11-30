from dataclasses import dataclass, replace

from mars_rover.rover import RoverState


@dataclass(frozen=True)
class GridRules:
    width: int
    height: int
    obstacles: frozenset[tuple[int, int]] = frozenset()

    def move_forward(self, rover: RoverState) -> RoverState:
        return replace(rover, x=rover.x + 1)
