import json
import sys
from pathlib import Path

from mars_rover.executor import execute
from mars_rover.grid import GridRules
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    payload = json.loads(Path(args[0]).read_text())
    map_data = payload["map"]
    start_data = payload["start"]
    mission = Mission(
        grid=GridRules(
            width=map_data["width"],
            height=map_data["height"],
            obstacles=frozenset(tuple(obstacle) for obstacle in map_data["obstacles"]),
        ),
        start=RoverState(
            x=start_data["x"],
            y=start_data["y"],
            heading=Heading[start_data["heading"]],
        ),
        commands=payload["commands"],
    )
    result = execute(mission)
    result_json = json.dumps(
        {"x": result.x, "y": result.y, "heading": result.heading.value}
    )
    print(result_json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
