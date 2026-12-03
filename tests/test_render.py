from mars_rover.cli import render_map
from mars_rover.grid import GridRules
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState


def test_cli_be_003_2_s1_given_maze_when_rendered_then_rows_top_down():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(2, 2), (3, 1)})),
        start=RoverState(x=0, y=0, heading=Heading.E),
        commands="FFFLFF",
    )
    result = RoverState(x=3, y=0, heading=Heading.N)
    visited = [(0, 0), (1, 0), (2, 0), (3, 0)]

    # WHEN
    rendered = render_map(mission, result, visited)

    # THEN
    assert rendered == (". . . . .\n" ". . # . .\n" ". . . # .\n" "S * * ^ .")


def test_cli_be_003_2_s2_given_blocked_when_rendered_then_start_unchanged():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(1, 2)})),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FRF",
    )
    result = RoverState(x=2, y=1, heading=Heading.E)
    visited = [(1, 1), (2, 1)]

    # WHEN
    rendered = render_map(mission, result, visited)

    # THEN
    assert rendered == (". . . . .\n" ". # . . .\n" ". S > . .\n" ". . . . .")


def test_cli_be_003_2_s3_given_square_when_rendered_then_arrow_wins():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset()),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FFRFFRFFRFFR",
    )
    result = RoverState(x=1, y=1, heading=Heading.N)
    visited = [
        (1, 1),
        (1, 2),
        (1, 3),
        (2, 3),
        (3, 3),
        (3, 2),
        (3, 1),
        (2, 1),
    ]

    # WHEN
    rendered = render_map(mission, result, visited)

    # THEN
    assert rendered == (". * * * .\n" ". * . * .\n" ". ^ * * .\n" ". . . . .")
