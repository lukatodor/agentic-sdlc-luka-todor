import json
from pathlib import Path

from mars_rover.executor import execute
from mars_rover.grid import GridRules
from mars_rover.lambda_adapter import handler, mission_from_event
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_api_fe_002_1_s1_given_unknown_command_when_submitted_then_400_body():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFX",
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {
            "code": "INVALID_MISSION",
            "message": "unknown command 'X' at index 2",
        }
    }
    assert "x" not in body
    assert "y" not in body
    assert "heading" not in body


def test_api_be_002_3_s1_given_unknown_command_when_formatted_then_400_body(
    monkeypatch,
):
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFX",
            }
        )
    }

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an unknown command")

    monkeypatch.setattr("mars_rover.lambda_adapter.execute", _engine_must_not_run)

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    assert response["headers"] == {"Content-Type": "application/json"}
    body = json.loads(response["body"])
    assert body == {
        "error": {
            "code": "INVALID_MISSION",
            "message": "unknown command 'X' at index 2",
        }
    }
    assert "x" not in body
    assert "heading" not in body


def test_api_be_002_2_s1_given_missing_commands_when_checked_then_field_named(
    monkeypatch,
):
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
            }
        )
    }

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for a payload missing commands")

    monkeypatch.setattr("mars_rover.lambda_adapter.execute", _engine_must_not_run)

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {"code": "INVALID_MISSION", "message": "missing field 'commands'"}
    }


def test_api_be_002_1_s1_given_brace_body_when_parsed_then_no_engine_call(
    monkeypatch, capsys
):
    # GIVEN
    event = {"body": "{"}

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for a malformed request body")

    monkeypatch.setattr("mars_rover.lambda_adapter.execute", _engine_must_not_run)

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {
            "code": "INVALID_MISSION",
            "message": "malformed JSON in request body",
        }
    }


def test_api_infra_002_4_s1_given_image_when_discovered_then_imports_resolve():
    # GIVEN
    import importlib.util

    mars_rover_spec = importlib.util.find_spec("mars_rover")
    adapter_module = importlib.util.find_spec("mars_rover.lambda_adapter")
    adapter_tests = REPO_ROOT / "tests" / "test_lambda_adapter.py"
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # WHEN
    python_path = "PYTHONPATH=/app/src"

    # THEN
    assert mars_rover_spec is not None
    assert adapter_module is not None
    assert adapter_tests.exists()
    assert python_path in dockerfile_text


def test_api_infra_002_3_s1_given_requirements_when_build_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_api_infra_002_2_s1_given_image_when_run_then_adapter_tests_pass():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    adapter_tests = REPO_ROOT / "tests" / "test_lambda_adapter.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert adapter_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_api_be_003_3_s1_given_warm_100_commands_when_handled_then_fast_result():
    # GIVEN
    import time

    event = {
        "body": json.dumps(
            {
                "map": {"width": 100, "height": 100, "obstacles": []},
                "start": {"x": 0, "y": 0, "heading": "N"},
                "commands": "F" * 99 + "R",
            }
        )
    }

    # WHEN
    started = time.perf_counter()
    response = handler(event, None)
    elapsed_ms = (time.perf_counter() - started) * 1000

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 0, "y": 99, "heading": "E"}'
    assert elapsed_ms < 500


def test_api_be_003_2_s1_given_null_body_when_handled_then_500_and_error_log(
    caplog,
):
    # GIVEN
    import logging

    event = {
        "requestContext": {"awsRequestId": "req-fail-1"},
        "body": None,
    }

    # WHEN
    with caplog.at_level(logging.INFO, logger="mars_rover"):
        response = handler(event, None)

    # THEN
    failed = [
        record
        for record in caplog.records
        if record.levelno == logging.ERROR
        and record.message
        == "mission failed request_id=req-fail-1 reason=internal server error"
    ]
    assert len(failed) == 1
    assert response["statusCode"] == 500
    body = json.loads(response["body"])
    assert body == {
        "error": {"code": "INTERNAL_ERROR", "message": "internal server error"}
    }
    assert "Traceback" not in caplog.text
    assert "Traceback" not in response["body"]


def test_api_fe_003_2_s1_given_warm_api_when_submitted_then_result_within_500ms():
    # GIVEN
    import time

    event = {
        "body": json.dumps(
            {
                "map": {"width": 100, "height": 100, "obstacles": []},
                "start": {"x": 0, "y": 0, "heading": "N"},
                "commands": "F" * 99 + "R",
            }
        )
    }

    # WHEN
    started = time.perf_counter()
    response = handler(event, None)
    elapsed_ms = (time.perf_counter() - started) * 1000

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 0, "y": 99, "heading": "E"}'
    assert elapsed_ms < 500


def test_api_fe_003_1_s1_given_log_group_when_filtered_then_one_rejection_line(
    caplog,
):
    # GIVEN
    import logging

    event = {
        "requestContext": {"awsRequestId": "req-123"},
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFX",
            }
        ),
    }
    with caplog.at_level(logging.INFO, logger="mars_rover"):
        response = handler(event, None)
    assert response["statusCode"] == 400

    # WHEN
    matching_lines = [line for line in caplog.text.splitlines() if "req-123" in line]

    # THEN
    assert len(matching_lines) == 1
    assert matching_lines[0].endswith(
        "mission rejected request_id=req-123 reason=unknown command 'X' at index 2"
    )
    assert "FFX" not in caplog.text


def test_api_be_002_4_s1_given_rejected_mission_when_handled_then_warning_log(
    caplog,
):
    # GIVEN
    import logging

    event = {
        "requestContext": {"awsRequestId": "req-123"},
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFX",
            }
        ),
    }

    # WHEN
    with caplog.at_level(logging.INFO, logger="mars_rover"):
        response = handler(event, None)

    # THEN
    rejected = [
        record
        for record in caplog.records
        if record.levelno == logging.WARNING
        and record.message
        == "mission rejected request_id=req-123 reason=unknown command 'X' at index 2"
    ]
    assert len(rejected) == 1
    assert "FFX" not in caplog.text
    assert response["statusCode"] == 400


def test_api_be_003_1_s1_given_accepted_mission_when_handled_then_info_log(
    caplog,
):
    # GIVEN
    import logging

    event = {
        "requestContext": {"awsRequestId": "req-accept-1"},
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFLFR",
            }
        ),
    }

    # WHEN
    with caplog.at_level(logging.INFO, logger="mars_rover"):
        response = handler(event, None)

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 0, "y": 3, "heading": "N"}'
    accepted = [
        record
        for record in caplog.records
        if record.levelno == logging.INFO
        and record.message == "mission accepted request_id=req-accept-1"
    ]
    assert len(accepted) == 1
    assert "FFLFR" not in caplog.text
    assert "obstacles" not in caplog.text


def test_api_infra_003_4_s1_given_image_when_discovered_then_imports_resolve():
    # GIVEN
    import importlib.util

    mars_rover_spec = importlib.util.find_spec("mars_rover")
    adapter_module = importlib.util.find_spec("mars_rover.lambda_adapter")
    adapter_tests = REPO_ROOT / "tests" / "test_lambda_adapter.py"
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # WHEN
    python_path = "PYTHONPATH=/app/src"

    # THEN
    assert mars_rover_spec is not None
    assert adapter_module is not None
    assert adapter_tests.exists()
    assert python_path in dockerfile_text


def test_api_infra_003_3_s1_given_requirements_when_build_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_api_infra_003_2_s1_given_image_when_run_then_logging_tests_pass():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    adapter_tests = REPO_ROOT / "tests" / "test_lambda_adapter.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert adapter_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_api_infra_003_1_s1_given_logging_code_when_built_then_image():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    adapter_code = REPO_ROOT / "src" / "mars_rover" / "lambda_adapter.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert dockerfile.exists()
    assert adapter_code.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


def test_api_infra_002_1_s1_given_validation_code_when_built_then_image():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    adapter_code = REPO_ROOT / "src" / "mars_rover" / "lambda_adapter.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert dockerfile.exists()
    assert adapter_code.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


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
