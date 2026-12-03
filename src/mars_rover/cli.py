import json
import sys
from pathlib import Path

from mars_rover.executor import execute, execute_with_visited
from mars_rover.mission import InvalidMissionError, Mission
from mars_rover.rover import RoverState

_ARROWS = {"N": "^", "E": ">", "S": "v", "W": "<"}


def render_map(
    mission: Mission,
    result: RoverState,
    visited: list[tuple[int, int]],
) -> str:
    obstacles = mission.grid.obstacles
    start = (mission.start.x, mission.start.y)
    final = (result.x, result.y)
    rows = []
    for y in range(mission.grid.height - 1, -1, -1):
        row = []
        for x in range(mission.grid.width):
            cell = (x, y)
            if cell in obstacles:
                symbol = "#"
            elif cell == final:
                symbol = _ARROWS[result.heading.value]
            elif cell == start:
                symbol = "S"
            elif cell in visited:
                symbol = "*"
            else:
                symbol = "."
            row.append(symbol)
        rows.append(" ".join(row))
    return "\n".join(rows)


def _load_mission(path: str) -> Mission:
    try:
        payload = json.loads(Path(path).read_text())
    except OSError:
        raise InvalidMissionError(f"cannot read mission file: {path}") from None
    except json.JSONDecodeError:
        raise InvalidMissionError("malformed JSON in mission file") from None
    return Mission.from_payload(payload)


def _format_result(result: RoverState) -> str:
    return json.dumps({"x": result.x, "y": result.y, "heading": result.heading.value})


def run_mission_file(path: str) -> str:
    return _format_result(execute(_load_mission(path)))


def run_mission_file_with_map(path: str) -> str:
    mission = _load_mission(path)
    result, visited = execute_with_visited(mission)
    return f"{render_map(mission, result, visited)}\n\n{_format_result(result)}"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    show_map = "--show" in args
    if show_map:
        args = [arg for arg in args if arg != "--show"]
    try:
        if show_map:
            output = run_mission_file_with_map(args[0])
        else:
            output = run_mission_file(args[0])
    except InvalidMissionError as error:
        print(f"{error.code}: {error}", file=sys.stderr)
        return 1
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
