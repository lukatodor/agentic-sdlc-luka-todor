import json

from mars_rover.mission import Mission


def mission_from_event(event: dict) -> Mission:
    return Mission.from_payload(json.loads(event["body"]))
