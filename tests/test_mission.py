import importlib.util
from pathlib import Path

import pytest

from mars_rover.mission import InvalidMissionError, Mission

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_mission_infra_001_1_s1_given_code_when_build_then_build_inputs():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    validation_code = REPO_ROOT / "src/mars_rover/mission.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert validation_code.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


def test_mission_infra_001_2_s1_given_image_when_container_runs_then_mission_tests():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    mission_tests = REPO_ROOT / "tests" / "test_mission.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert mission_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_mission_infra_001_3_s1_given_requirements_when_build_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_mission_infra_001_4_s1_given_image_when_pytest_runs_then_imports_resolve():
    # GIVEN
    mission_module = importlib.util.find_spec("mars_rover.mission")
    mission_tests = REPO_ROOT / "tests" / "test_mission.py"

    # WHEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # THEN
    assert mission_module is not None
    assert mission_tests.exists()
    assert "PYTHONPATH=/app/src" in dockerfile_text


def test_mission_be_001_1_s1_given_start_x_equals_width_when_validated_then_outside():
    # GIVEN
    payload = {
        "map": {"width": 5, "height": 4, "obstacles": []},
        "start": {"x": 5, "y": 1, "heading": "N"},
        "commands": "F",
    }

    # WHEN
    with pytest.raises(InvalidMissionError) as exc_info:
        Mission.from_payload(payload)

    # THEN
    assert exc_info.value.code == "INVALID_MISSION"
    assert str(exc_info.value) == "start cell (5, 1) is outside the 5x4 map"


def test_mission_be_001_2_s1_given_negative_obstacle_when_validated_then_outside():
    # GIVEN
    payload = {
        "map": {"width": 5, "height": 4, "obstacles": [[-1, 2]]},
        "start": {"x": 1, "y": 1, "heading": "N"},
        "commands": "F",
    }

    # WHEN
    with pytest.raises(InvalidMissionError) as exc_info:
        Mission.from_payload(payload)

    # THEN
    assert exc_info.value.code == "INVALID_MISSION"
    assert str(exc_info.value) == "obstacle (-1, 2) is outside the 5x4 map"


def test_mission_be_001_3_s1_given_start_on_obstacle_when_validated_then_rejected():
    # GIVEN
    payload = {
        "map": {"width": 5, "height": 4, "obstacles": [[1, 1]]},
        "start": {"x": 1, "y": 1, "heading": "N"},
        "commands": "F",
    }

    # WHEN
    with pytest.raises(InvalidMissionError) as exc_info:
        Mission.from_payload(payload)

    # THEN
    assert exc_info.value.code == "INVALID_MISSION"
    assert str(exc_info.value) == "start cell (1, 1) is on an obstacle"


def test_mission_infra_002_1_s1_given_validation_code_when_built_then_image():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    validation_code = REPO_ROOT / "src" / "mars_rover" / "mission.py"
    mission_tests = REPO_ROOT / "tests" / "test_mission.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert dockerfile.exists()
    assert validation_code.exists()
    assert mission_tests.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


def test_mission_infra_002_2_s1_given_image_when_run_then_mission_tests_pass():
    # GIVEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()
    mission_tests = REPO_ROOT / "tests" / "test_mission.py"

    # WHEN
    command = "CMD"

    # THEN
    assert mission_tests.exists()
    assert command in dockerfile_text
    assert "pytest tests/ -v --tb=short" in dockerfile_text


def test_mission_infra_002_3_s1_given_requirements_when_built_then_pytest_pinned():
    # GIVEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()
    requirements_text = (REPO_ROOT / "requirements.txt").read_text()

    # WHEN
    install_command = "RUN pip install --no-cache-dir -r requirements.txt"

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert install_command in dockerfile_text


def test_mission_infra_002_4_s1_given_image_when_discovered_then_imports_resolve():
    # GIVEN
    mission_module = importlib.util.find_spec("mars_rover.mission")
    mission_tests = REPO_ROOT / "tests" / "test_mission.py"
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # WHEN
    python_path = "PYTHONPATH=/app/src"

    # THEN
    assert mission_module is not None
    assert mission_tests.exists()
    assert python_path in dockerfile_text


def test_mission_be_002_1_s1_given_unknown_command_when_validated_then_rejected():
    # GIVEN
    payload = {
        "map": {"width": 5, "height": 4, "obstacles": []},
        "start": {"x": 1, "y": 1, "heading": "N"},
        "commands": "FFX",
    }

    # WHEN
    with pytest.raises(InvalidMissionError) as exc_info:
        Mission.from_payload(payload)

    # THEN
    assert exc_info.value.code == "INVALID_MISSION"
    assert str(exc_info.value) == "unknown command 'X' at index 2"


def test_mission_be_002_2_s1_given_unknown_heading_when_validated_then_rejected():
    # GIVEN
    payload = {
        "map": {"width": 5, "height": 4, "obstacles": []},
        "start": {"x": 1, "y": 1, "heading": "Q"},
        "commands": "F",
    }

    # WHEN
    with pytest.raises(InvalidMissionError) as exc_info:
        Mission.from_payload(payload)

    # THEN
    assert exc_info.value.code == "INVALID_MISSION"
    assert str(exc_info.value) == "unknown heading 'Q'"
