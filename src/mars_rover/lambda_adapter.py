import json
import logging

from mars_rover.executor import execute
from mars_rover.mission import InvalidMissionError, Mission

_JSON_HEADERS = {"Content-Type": "application/json"}
_LOGGER = logging.getLogger(__name__)


def _request_id(event: dict) -> str:
    return event.get("requestContext", {}).get("awsRequestId", "unknown")


def _error_response(status_code: int, code: str, message: str) -> dict:
    body = json.dumps({"error": {"code": code, "message": message}})
    return {"statusCode": status_code, "headers": _JSON_HEADERS, "body": body}


def mission_from_event(event: dict) -> Mission:
    return Mission.from_payload(json.loads(event["body"]))


def handler(event: dict, context: object) -> dict:
    try:
        mission = mission_from_event(event)
        result = execute(mission)
    except json.JSONDecodeError:
        _LOGGER.warning(
            "mission rejected request_id=%s reason=malformed JSON in request body",
            _request_id(event),
        )
        return _error_response(400, "INVALID_MISSION", "malformed JSON in request body")
    except InvalidMissionError as error:
        _LOGGER.warning(
            "mission rejected request_id=%s reason=%s",
            _request_id(event),
            str(error),
        )
        return _error_response(400, error.code, str(error))
    except Exception:
        _LOGGER.error(
            "mission failed request_id=%s reason=internal server error",
            _request_id(event),
        )
        return _error_response(500, "INTERNAL_ERROR", "internal server error")
    _LOGGER.info("mission accepted request_id=%s", _request_id(event))
    body = json.dumps({"x": result.x, "y": result.y, "heading": result.heading.value})
    return {"statusCode": 200, "headers": _JSON_HEADERS, "body": body}
