from mars_rover.executor import execute, execute_with_visited
from mars_rover.grid import GridRules
from mars_rover.mission import Mission
from mars_rover.rover import Heading, RoverState


def test_nav_be_001_3_s1_given_ffrff_when_execute_then_final_state_mission_unchanged():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset()),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FFRFF",
    )
    original = mission

    # WHEN
    result = execute(mission)

    # THEN
    assert result == RoverState(x=3, y=3, heading=Heading.E)
    assert mission == original


def test_nav_be_002_3_s1_given_blocked_ffr_when_execute_then_final_state():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(1, 2)})),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FFR",
    )
    original = mission

    # WHEN
    result = execute(mission)

    # THEN
    assert result == RoverState(x=1, y=1, heading=Heading.E)
    assert mission == original


def test_nav_be_002_3_s2_given_blocked_frf_when_execute_then_final_state():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(1, 2)})),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FRF",
    )
    original = mission

    # WHEN
    result = execute(mission)

    # THEN
    assert result == RoverState(x=2, y=1, heading=Heading.E)
    assert mission == original


def test_cli_be_003_1_s1_given_maze_when_traced_then_visited_and_result():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(2, 2), (3, 1)})),
        start=RoverState(x=0, y=0, heading=Heading.E),
        commands="FFFLFF",
    )

    # WHEN
    result, visited = execute_with_visited(mission)

    # THEN
    assert visited == [(0, 0), (1, 0), (2, 0), (3, 0)]
    assert result == RoverState(x=3, y=0, heading=Heading.N)
    assert execute(mission) == result


def test_cli_be_003_1_s2_given_blocked_when_traced_then_no_cell_added():
    # GIVEN
    mission = Mission(
        grid=GridRules(width=5, height=4, obstacles=frozenset({(1, 2)})),
        start=RoverState(x=1, y=1, heading=Heading.N),
        commands="FRF",
    )

    # WHEN
    result, visited = execute_with_visited(mission)

    # THEN
    assert visited == [(1, 1), (2, 1)]
    assert result == RoverState(x=2, y=1, heading=Heading.E)
