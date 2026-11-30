from mars_rover.grid import GridRules
from mars_rover.rover import Heading, RoverState


def test_nav_be_001_2_s1_given_rover_east_when_move_forward_then_moves_east():
    # GIVEN
    grid = GridRules(width=5, height=4, obstacles=frozenset())
    rover = RoverState(x=2, y=1, heading=Heading.E)

    # WHEN
    moved = grid.move_forward(rover)

    # THEN
    assert moved == RoverState(x=3, y=1, heading=Heading.E)
