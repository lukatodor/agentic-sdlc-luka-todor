import json
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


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


def test_mission_fe_001_1_s1_given_start_outside_when_cli_runs_then_stderr_error(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 5, "y": 1, "heading": "N"},
                "commands": "F",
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
    assert completed.stderr.strip() == (
        "INVALID_MISSION: start cell (5, 1) is outside the 5x4 map"
    )
    assert completed.stdout == ""
    assert completed.returncode != 0


def test_mission_fe_002_1_s1_given_unknown_command_when_cli_then_stderr_error(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFX",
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
    assert completed.stderr.strip() == "INVALID_MISSION: unknown command 'X' at index 2"
    assert completed.stdout == ""
    assert completed.returncode != 0


def test_cli_fe_001_1_s1_given_canonical_mission_when_run_then_result_only(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}'
    )

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stdout == '{"x": 0, "y": 3, "heading": "N"}\n'
    assert completed.stderr == ""
    assert completed.returncode == 0


def test_cli_fe_001_1_s2_given_blocked_mission_when_run_then_result_only(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[1,2]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFR"}'
    )

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stdout == '{"x": 1, "y": 1, "heading": "E"}\n'
    assert completed.stderr == ""
    assert completed.returncode == 0


def test_cli_be_001_3_s1_given_valid_mission_when_main_runs_then_stdout_only(
    tmp_path, capsys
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
    from mars_rover.cli import main

    exit_code = main([str(mission_file)])

    # THEN
    captured = capsys.readouterr()
    assert captured.out == '{"x": 3, "y": 3, "heading": "E"}\n'
    assert captured.err == ""
    assert exit_code == 0


def test_cli_be_001_2_s1_given_engine_result_when_formatted_then_contract_json(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}'
    )

    # WHEN
    from mars_rover.cli import run_mission_file

    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 0, "y": 3, "heading": "N"}'
    assert "obstacle" not in result_json
    assert "commands" not in result_json


def test_cli_be_001_1_s1_given_mission_file_when_read_then_domain_values(
    monkeypatch, tmp_path
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}'
    )
    calls = []

    def spy_execute(mission):
        calls.append(mission)
        from mars_rover.rover import Heading, RoverState

        return RoverState(x=0, y=3, heading=Heading.N)

    monkeypatch.setattr("mars_rover.cli.execute", spy_execute)

    # WHEN
    from mars_rover.cli import run_mission_file

    run_mission_file(str(mission_file))

    # THEN
    assert len(calls) == 1
    mission = calls[0]
    assert mission.grid.width == 5
    assert mission.grid.height == 4
    assert mission.grid.obstacles == frozenset({(2, 2), (3, 1)})
    assert (mission.start.x, mission.start.y) == (1, 1)
    assert mission.start.heading.value == "N"
    assert mission.commands == "FFLFR"


def test_cli_infra_001_4_s1_given_image_when_pytest_runs_then_imports_resolve():
    # GIVEN
    import importlib.util

    mars_rover_spec = importlib.util.find_spec("mars_rover")
    cli_module = importlib.util.find_spec("mars_rover.cli")
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"

    # WHEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # THEN
    assert mars_rover_spec is not None
    assert cli_module is not None
    assert cli_tests.exists()
    assert "PYTHONPATH=/app/src" in dockerfile_text


def test_cli_infra_001_3_s1_given_requirements_when_build_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_cli_be_002_2_s1_given_missing_commands_when_checked_then_field_named(
    tmp_path, monkeypatch, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"}}'
    )

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for a payload missing commands")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    from mars_rover.cli import main

    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == "INVALID_MISSION: missing field 'commands'"


def test_cli_be_002_1_s1_given_malformed_json_when_parsed_then_invalid_mission(
    tmp_path, monkeypatch, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text("{")

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for a malformed mission file")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    from mars_rover.cli import main

    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == ("INVALID_MISSION: malformed JSON in mission file")


def test_cli_infra_002_4_s1_given_image_when_discovered_then_imports_resolve():
    # GIVEN
    import importlib.util

    mars_rover_spec = importlib.util.find_spec("mars_rover")
    cli_module = importlib.util.find_spec("mars_rover.cli")
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # WHEN
    python_path = "PYTHONPATH=/app/src"

    # THEN
    assert mars_rover_spec is not None
    assert cli_module is not None
    assert cli_tests.exists()
    assert python_path in dockerfile_text


def test_cli_infra_002_3_s1_given_requirements_when_build_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_cli_infra_002_2_s1_given_image_when_run_then_cli_tests_pass():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert cli_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_cli_be_002_3_s1_given_unknown_command_when_mapped_then_error_line(
    tmp_path, monkeypatch, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}'
    )

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an unknown command")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    from mars_rover.cli import main

    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == ("INVALID_MISSION: unknown command 'X' at index 2")


def test_cli_fe_002_1_s1_given_malformed_file_when_run_then_stderr_only(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text("{")

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stderr.strip() == (
        "INVALID_MISSION: malformed JSON in mission file"
    )
    assert completed.stdout == ""
    assert completed.returncode != 0


def test_cli_fe_002_2_s1_given_unknown_command_when_run_then_stderr_and_no_result(
    tmp_path,
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}'
    )

    # WHEN
    completed = subprocess.run(
        [sys.executable, "-m", "mars_rover.cli", str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN
    assert completed.stderr.strip() == (
        "INVALID_MISSION: unknown command 'X' at index 2"
    )
    assert completed.stdout == ""
    assert completed.returncode != 0


def test_cli_infra_002_1_s1_given_cli_code_when_built_then_image():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    cli_code = REPO_ROOT / "src" / "mars_rover" / "cli.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert dockerfile.exists()
    assert cli_code.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


def test_cli_infra_001_2_s1_given_image_when_container_runs_then_cli_tests():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert cli_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_cli_infra_001_1_s1_given_cli_code_when_built_then_image():
    # GIVEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()
    cli_code = REPO_ROOT / "src" / "mars_rover" / "cli.py"

    # WHEN
    build_inputs = ("FROM python:3.12-slim", "COPY src/ src/")

    # THEN
    assert cli_code.exists()
    assert all(entry in dockerfile_text for entry in build_inputs)


def test_cli_infra_001_5_s1_given_passing_suite_when_run_then_example_mission():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    example_mission = REPO_ROOT / "examples" / "mission.json"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert example_mission.exists()
    assert "COPY examples/ examples/" in dockerfile_text
    cmd = (
        'CMD ["sh", "-c", '
        '"pytest tests/ -v --tb=short '
        '&& python -m mars_rover.cli examples/mission.json"]'
    )
    assert cmd in dockerfile_text

    from mars_rover.cli import run_mission_file

    assert run_mission_file(str(example_mission)) == '{"x": 0, "y": 3, "heading": "N"}'


def test_cli_be_002_4_s1_given_unreadable_path_when_run_then_invalid_mission_line(
    tmp_path, capsys
):
    # GIVEN
    missing_path = tmp_path / "does-not-exist.json"
    directory_path = tmp_path

    # WHEN
    from mars_rover.cli import main

    exit_code_missing = main([str(missing_path)])
    captured_missing = capsys.readouterr()
    exit_code_directory = main([str(directory_path)])
    captured_directory = capsys.readouterr()

    # THEN
    assert exit_code_missing != 0
    assert captured_missing.out == ""
    assert captured_missing.err.count("\n") == 1
    assert captured_missing.err.startswith("INVALID_MISSION: cannot read mission file")
    assert "Traceback" not in captured_missing.err
    assert exit_code_directory != 0
    assert captured_directory.out == ""
    assert captured_directory.err.count("\n") == 1
    assert captured_directory.err.startswith(
        "INVALID_MISSION: cannot read mission file"
    )
    assert "Traceback" not in captured_directory.err


def test_cli_infra_003_1_s1_given_code_when_built_then_image():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    cli_code = REPO_ROOT / "src" / "mars_rover" / "cli.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert dockerfile.exists()
    assert cli_code.exists()
    assert "FROM python:3.12-slim" in dockerfile_text
    assert "COPY src/ src/" in dockerfile_text


def test_cli_infra_003_2_s1_given_image_when_run_then_cli_tests():
    # GIVEN
    dockerfile = REPO_ROOT / "Dockerfile"
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"

    # WHEN
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert cli_tests.exists()
    assert "pytest tests/ -v --tb=short" in dockerfile_text
    assert "CMD" in dockerfile_text


def test_cli_infra_003_3_s1_given_requirements_when_built_then_pytest_pinned():
    # GIVEN
    requirements = REPO_ROOT / "requirements.txt"
    dockerfile = REPO_ROOT / "Dockerfile"

    # WHEN
    requirements_text = requirements.read_text()
    dockerfile_text = dockerfile.read_text()

    # THEN
    assert "pytest==8.3.4" in requirements_text
    assert "RUN pip install --no-cache-dir -r requirements.txt" in dockerfile_text


def test_cli_infra_003_4_s1_given_image_when_discovered_then_imports_resolve():
    # GIVEN
    import importlib.util

    mars_rover_spec = importlib.util.find_spec("mars_rover")
    cli_module = importlib.util.find_spec("mars_rover.cli")
    cli_tests = REPO_ROOT / "tests" / "test_cli.py"

    # WHEN
    dockerfile_text = (REPO_ROOT / "Dockerfile").read_text()

    # THEN
    assert mars_rover_spec is not None
    assert cli_module is not None
    assert cli_tests.exists()
    assert "PYTHONPATH=/app/src" in dockerfile_text


def test_cli_fe_003_1_s1_given_maze_when_show_then_map_and_result(capsys):
    # GIVEN
    from mars_rover.cli import main

    mission_file = REPO_ROOT / "examples" / "maze.json"

    # WHEN
    exit_code = main(["--show", str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == (
        ". . . . .\n"
        ". . # . .\n"
        ". . . # .\n"
        "S * * ^ .\n"
        "\n"
        '{"x": 3, "y": 0, "heading": "N"}\n'
    )
    assert captured.err == ""
    assert exit_code == 0


def test_cli_fe_003_1_s2_given_blocked_when_show_then_blocked_map(capsys):
    # GIVEN
    from mars_rover.cli import main

    mission_file = REPO_ROOT / "examples" / "blocked.json"

    # WHEN
    exit_code = main(["--show", str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == (
        ". . . . .\n"
        ". # . . .\n"
        ". S > . .\n"
        ". . . . .\n"
        "\n"
        '{"x": 2, "y": 1, "heading": "E"}\n'
    )
    assert captured.err == ""
    assert exit_code == 0


def test_cli_fe_003_1_s3_given_square_when_show_then_closed_trajectory(capsys):
    # GIVEN
    from mars_rover.cli import main

    mission_file = REPO_ROOT / "examples" / "square.json"

    # WHEN
    exit_code = main(["--show", str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == (
        ". * * * .\n"
        ". * . * .\n"
        ". ^ * * .\n"
        ". . . . .\n"
        "\n"
        '{"x": 1, "y": 1, "heading": "N"}\n'
    )
    assert captured.err == ""
    assert exit_code == 0


def test_cli_fe_003_2_s1_given_no_show_flag_when_run_then_json_only(capsys):
    # GIVEN
    from mars_rover.cli import main

    mission_file = REPO_ROOT / "examples" / "maze.json"

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == '{"x": 3, "y": 0, "heading": "N"}\n'
    assert captured.err == ""
    assert exit_code == 0


def test_cli_fe_003_3_s1_given_invalid_command_when_show_then_error_only(
    capsys, tmp_path
):
    # GIVEN
    from mars_rover.cli import main

    mission_file = tmp_path / "invalid.json"
    mission_file.write_text(
        '{"map": {"width": 5, "height": 4, "obstacles": []}, '
        '"start": {"x": 1, "y": 1, "heading": "N"}, '
        '"commands": "FFX"}'
    )

    # WHEN
    exit_code = main(["--show", str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == ""
    assert captured.err == "INVALID_MISSION: unknown command 'X' at index 2\n"
    assert exit_code == 1
