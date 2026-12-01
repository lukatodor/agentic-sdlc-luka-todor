from dataclasses import dataclass
from typing import Self

from mars_rover.grid import GridRules
from mars_rover.rover import Heading, RoverState


class InvalidMissionError(Exception):
    code = "INVALID_MISSION"


def _is_outside(x: int, y: int, width: int, height: int) -> bool:
    return not (0 <= x < width and 0 <= y < height)


@dataclass(frozen=True)
class Mission:
    grid: GridRules
    start: RoverState
    commands: str

    @classmethod
    def from_payload(cls, payload: dict) -> Self:
        for field in ("map", "start", "commands"):
            if field not in payload:
                raise InvalidMissionError(f"missing field '{field}'")
        map_data = payload["map"]
        start_data = payload["start"]
        width = map_data["width"]
        height = map_data["height"]
        x = start_data["x"]
        y = start_data["y"]
        if _is_outside(x, y, width, height):
            raise InvalidMissionError(
                f"start cell ({x}, {y}) is outside the {width}x{height} map"
            )
        obstacles = frozenset(tuple(obstacle) for obstacle in map_data["obstacles"])
        for obstacle_x, obstacle_y in obstacles:
            if _is_outside(obstacle_x, obstacle_y, width, height):
                raise InvalidMissionError(
                    f"obstacle ({obstacle_x}, {obstacle_y}) is outside the "
                    f"{width}x{height} map"
                )
        if (x, y) in obstacles:
            raise InvalidMissionError(f"start cell ({x}, {y}) is on an obstacle")
        commands = payload["commands"]
        for index, command in enumerate(commands):
            if command not in {"F", "L", "R"}:
                raise InvalidMissionError(
                    f"unknown command '{command}' at index {index}"
                )
        heading_name = start_data["heading"]
        try:
            heading = Heading[heading_name]
        except KeyError:
            raise InvalidMissionError(f"unknown heading '{heading_name}'") from None
        return cls(
            grid=GridRules(width=width, height=height, obstacles=obstacles),
            start=RoverState(
                x=x,
                y=y,
                heading=heading,
            ),
            commands=commands,
        )
