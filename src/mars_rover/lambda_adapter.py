import json

from mars_rover.grid import GridRules
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState


def mission_from_event(event: dict) -> Mission:
    payload = json.loads(event["body"])
    map_data = payload["map"]
    start_data = payload["start"]
    return Mission(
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
