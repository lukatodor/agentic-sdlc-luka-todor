from dataclasses import dataclass

from mars_rover.grid import GridRules
from mars_rover.rover import RoverState


@dataclass(frozen=True)
class Mission:
    grid: GridRules
    start: RoverState
    commands: str
