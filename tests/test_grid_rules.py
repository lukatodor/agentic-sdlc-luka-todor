from mars_rover.grid import GridRules
from mars_rover.rover import Heading, RoverState


def test_nav_be_002_1_s1_given_obstacle_ahead_when_forward_then_impassable():
    # GIVEN
    grid = GridRules(width=5, height=4, obstacles=frozenset({(1, 2)}))
    rover = RoverState(x=1, y=1, heading=Heading.N)

    # WHEN
    target = rover.move_forward()

    # THEN
    assert grid.can_enter((target.x, target.y)) is False


def test_nav_be_002_2_s1_given_north_boundary_when_forward_then_impassable():
    # GIVEN
    grid = GridRules(width=5, height=4, obstacles=frozenset())
    rover = RoverState(x=4, y=3, heading=Heading.N)

    # WHEN
    target = rover.move_forward()

    # THEN
    assert grid.can_enter((target.x, target.y)) is False
