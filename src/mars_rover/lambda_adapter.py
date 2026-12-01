import json

from mars_rover.executor import execute
from mars_rover.mission import Mission

_JSON_HEADERS = {"Content-Type": "application/json"}


def mission_from_event(event: dict) -> Mission:
    return Mission.from_payload(json.loads(event["body"]))


def handler(event: dict, context: object) -> dict:
    result = execute(mission_from_event(event))
    body = json.dumps({"x": result.x, "y": result.y, "heading": result.heading.value})
    return {"statusCode": 200, "headers": _JSON_HEADERS, "body": body}
