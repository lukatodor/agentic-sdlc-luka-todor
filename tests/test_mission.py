from pathlib import Path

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
    assert 'CMD ["pytest", "tests/", "-v", "--tb=short"]' in dockerfile_text
