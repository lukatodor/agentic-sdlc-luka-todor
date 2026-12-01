from dataclasses import dataclass
from typing import Self

from mars_rover.grid import GridRules
from mars_rover.rover import Heading, RoverState


@dataclass(frozen=True)
class Mission:
    grid: GridRules
    start: RoverState
    commands: str

    @classmethod
    def from_payload(cls, payload: dict) -> Self:
        map_data = payload["map"]
        start_data = payload["start"]
        return cls(
            grid=GridRules(
                width=map_data["width"],
                height=map_data["height"],
                obstacles=frozenset(
                    tuple(obstacle) for obstacle in map_data["obstacles"]
                ),
            ),
            start=RoverState(
                x=start_data["x"],
                y=start_data["y"],
                heading=Heading[start_data["heading"]],
            ),
            commands=payload["commands"],
        )
