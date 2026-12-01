import json

from mars_rover.executor import execute
from mars_rover.grid import GridRules
from mars_rover.lambda_adapter import handler, mission_from_event
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState


def test_api_be_001_1_s1_given_proxy_event_when_mission_built_then_engine_result():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFLFR",
            }
        )
    }
    expected = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(2, 2), (3, 1)})),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FFLFR",
    )

    # WHEN
    mission = mission_from_event(event)
    result = execute(mission)

    # THEN
    assert mission == expected
    assert result == RoverState(x=0, y=3, heading=Heading.N)


def test_api_be_001_2_s1_given_canonical_event_when_handler_then_200_result():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFLFR",
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 200
    assert response["headers"] == {"Content-Type": "application/json"}
    assert response["body"] == '{"x": 0, "y": 3, "heading": "N"}'


def test_api_fe_001_1_s1_given_canonical_mission_when_submitted_then_client_gets_json():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFLFR",
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 0, "y": 3, "heading": "N"}'
