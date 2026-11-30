from mars_rover.rover import Heading, RoverState


def test_nav_be_001_1_s1_given_rover_facing_north_when_turn_right_then_faces_east():
    # GIVEN
    rover = RoverState(x=2, y=1, heading=Heading.N)

    # WHEN
    turned = rover.turn_right()

    # THEN
    assert turned == RoverState(x=2, y=1, heading=Heading.E)


def test_nav_be_001_1_s2_given_rover_facing_north_when_turn_left_then_faces_west():
    # GIVEN
    rover = RoverState(x=2, y=1, heading=Heading.N)

    # WHEN
    turned = rover.turn_left()

    # THEN
    assert turned == RoverState(x=2, y=1, heading=Heading.W)
