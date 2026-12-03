import json
import subprocess
import sys


def test_nav_fe_001_1_s1_given_mission_file_when_cli_runs_then_prints_result_json(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFRFF",
            }
        )
    )

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stdout.strip() == '{"x": 3, "y": 3, "heading": "E"}'
    assert completed.returncode == 0


def test_nav_fe_002_1_s1_given_blocked_mission_when_cli_runs_then_prints_result(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[1, 2]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFR",
            }
        )
    )

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stdout.strip() == '{"x": 1, "y": 1, "heading": "E"}'
    assert completed.returncode == 0
