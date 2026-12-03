import json

from mars_rover.cli import main, run_mission_file
from mars_rover.lambda_adapter import handler


def test_nav_story_001_s1_given_ffrff_mission_when_executed_then_result_json(tmp_path):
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
    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 3, "y": 3, "heading": "E"}'


def test_nav_story_001_s2_given_rrr_mission_when_executed_then_result_json(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 2, "y": 1, "heading": "N"},
                "commands": "RRR",
            }
        )
    )

    # WHEN
    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 2, "y": 1, "heading": "W"}'


def test_nav_story_002_s1_given_obstacle_ffr_when_executed_then_result_json(tmp_path):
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
    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 1, "y": 1, "heading": "E"}'


def test_nav_story_002_s2_given_boundary_ffr_when_executed_then_result_json(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 4, "y": 3, "heading": "N"},
                "commands": "FFR",
            }
        )
    )

    # WHEN
    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 4, "y": 3, "heading": "E"}'


def test_nav_story_002_s3_given_obstacle_frf_when_executed_then_result_json(tmp_path):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[1, 2]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FRF",
            }
        )
    )

    # WHEN
    result_json = run_mission_file(str(mission_file))

    # THEN
    assert result_json == '{"x": 2, "y": 1, "heading": "E"}'


def test_api_story_001_s1_given_canonical_mission_when_posted_then_200_result():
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


def test_api_story_001_s2_given_free_map_when_posted_then_200_result():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "FFRFF",
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 3, "y": 3, "heading": "E"}'


def test_mission_story_001_s1_given_start_outside_when_e2e_then_rejected(
    tmp_path, monkeypatch, capsys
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

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an invalid mission")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == (
        "INVALID_MISSION: start cell (5, 1) is outside the 5x4 map"
    )


def test_mission_story_001_s2_given_start_on_obstacle_when_e2e_then_rejected(
    tmp_path, monkeypatch, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": [[1, 1]]},
                "start": {"x": 1, "y": 1, "heading": "N"},
                "commands": "F",
            }
        )
    )

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an invalid mission")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == (
        "INVALID_MISSION: start cell (1, 1) is on an obstacle"
    )


def test_mission_story_002_s1_given_unknown_command_when_e2e_then_rejected(
    tmp_path, monkeypatch, capsys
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

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an invalid mission")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == "INVALID_MISSION: unknown command 'X' at index 2"


def test_mission_story_002_s2_given_unknown_heading_when_e2e_then_rejected(
    tmp_path, monkeypatch, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "Q"},
                "commands": "F",
            }
        )
    )

    def _engine_must_not_run(*args, **kwargs):
        raise AssertionError("engine executed for an invalid mission")

    monkeypatch.setattr("mars_rover.cli.execute", _engine_must_not_run)

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert exit_code != 0
    assert captured.out == ""
    assert captured.err.strip() == "INVALID_MISSION: unknown heading 'Q'"


def test_api_story_002_s2_given_unknown_heading_when_submitted_then_400():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "Q"},
                "commands": "F",
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {"code": "INVALID_MISSION", "message": "unknown heading 'Q'"}
    }


def test_api_story_002_s3_given_malformed_json_when_submitted_then_400():
    # GIVEN
    event = {"body": "{"}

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


def test_api_story_002_s4_given_missing_field_when_submitted_then_400():
    # GIVEN
    event = {
        "body": json.dumps(
            {
                "map": {"width": 5, "height": 4, "obstacles": []},
                "start": {"x": 1, "y": 1, "heading": "N"},
            }
        )
    }

    # WHEN
    response = handler(event, None)

    # THEN
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {"code": "INVALID_MISSION", "message": "missing field 'commands'"}
    }


def test_api_story_003_s2_given_warm_100_commands_when_submitted_then_accepted(
    caplog,
):
    # GIVEN
    import logging
    import time

    event = {
        "requestContext": {"awsRequestId": "req-warm-1"},
        "body": json.dumps(
            {
                "map": {"width": 100, "height": 100, "obstacles": []},
                "start": {"x": 0, "y": 0, "heading": "N"},
                "commands": "F" * 99 + "R",
            }
        ),
    }

    # WHEN
    with caplog.at_level(logging.INFO, logger="mars_rover"):
        started = time.perf_counter()
        response = handler(event, None)
        elapsed_ms = (time.perf_counter() - started) * 1000

    # THEN
    assert response["statusCode"] == 200
    assert response["body"] == '{"x": 0, "y": 99, "heading": "E"}'
    assert "mission accepted request_id=req-warm-1" in caplog.text
    assert elapsed_ms < 500


def test_api_story_003_s1_given_rejected_mission_when_submitted_then_logged(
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
    assert response["statusCode"] == 400
    body = json.loads(response["body"])
    assert body == {
        "error": {
            "code": "INVALID_MISSION",
            "message": "unknown command 'X' at index 2",
        }
    }
    assert (
        "mission rejected request_id=req-123 "
        "reason=unknown command 'X' at index 2" in caplog.text
    )
    assert "FFX" not in caplog.text


def test_api_story_002_s1_given_unknown_command_when_submitted_then_400():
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


def test_cli_story_002_s1_given_malformed_json_when_run_then_rejected(tmp_path, capsys):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text("{")

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.err.strip() == ("INVALID_MISSION: malformed JSON in mission file")
    assert captured.out == ""
    assert exit_code != 0


def test_cli_story_002_s2_given_missing_commands_when_run_then_rejected(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"}}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.err.strip() == "INVALID_MISSION: missing field 'commands'"
    assert captured.out == ""
    assert exit_code != 0


def test_cli_story_002_s3_given_unknown_command_when_run_then_rejected(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.err.strip() == ("INVALID_MISSION: unknown command 'X' at index 2")
    assert captured.out == ""
    assert exit_code != 0


def test_cli_story_002_s4_given_unknown_heading_when_run_then_rejected(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"Q"},"commands":"F"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.err.strip() == "INVALID_MISSION: unknown heading 'Q'"
    assert captured.out == ""
    assert exit_code != 0


def test_cli_story_002_s5_given_start_outside_when_run_then_rejected(tmp_path, capsys):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":5,"y":1,"heading":"N"},"commands":"F"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.err.strip() == (
        "INVALID_MISSION: start cell (5, 1) is outside the 5x4 map"
    )
    assert captured.out == ""
    assert exit_code != 0


def test_cli_story_001_s1_given_obstacles_fflfr_when_run_then_canonical_result(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == '{"x": 0, "y": 3, "heading": "N"}\n'
    assert captured.err == ""
    assert exit_code == 0


def test_cli_story_001_s2_given_free_map_ffrff_when_run_then_result(tmp_path, capsys):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFRFF"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == '{"x": 3, "y": 3, "heading": "E"}\n'
    assert captured.err == ""
    assert exit_code == 0


def test_cli_story_001_s3_given_blocked_ffr_when_run_then_result(tmp_path, capsys):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[1,2]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFR"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == '{"x": 1, "y": 1, "heading": "E"}\n'
    assert captured.err == ""
    assert exit_code == 0


def test_cli_story_003_s1_given_maze_when_run_with_show_then_map_and_result(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":0,"y":0,"heading":"E"},"commands":"FFFLFF"}'
    )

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


def test_cli_story_003_s2_given_blocked_when_run_with_show_then_blocked_map(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[1,2]]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FRF"}'
    )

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


def test_cli_story_003_s3_given_square_when_run_with_show_then_closed_trajectory(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFRFFRFFRFFR"}'
    )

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


def test_cli_story_003_s4_given_invalid_when_run_with_show_then_no_map(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[]},'
        '"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}'
    )

    # WHEN
    exit_code = main(["--show", str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == ""
    assert captured.err.strip() == "INVALID_MISSION: unknown command 'X' at index 2"
    assert exit_code != 0


def test_cli_story_003_s5_given_maze_when_run_without_show_then_json_only(
    tmp_path, capsys
):
    # GIVEN
    mission_file = tmp_path / "mission.json"
    mission_file.write_text(
        '{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},'
        '"start":{"x":0,"y":0,"heading":"E"},"commands":"FFFLFF"}'
    )

    # WHEN
    exit_code = main([str(mission_file)])
    captured = capsys.readouterr()

    # THEN
    assert captured.out == '{"x": 3, "y": 0, "heading": "N"}\n'
    assert captured.err == ""
    assert exit_code == 0
