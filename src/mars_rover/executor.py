from mars_rover.mission import Mission
from mars_rover.rover import RoverState


def execute(mission: Mission) -> RoverState:
    state = mission.start
    for command in mission.commands:
        if command == "F":
            moved = state.move_forward()
            if mission.grid.can_enter((moved.x, moved.y)):
                state = moved
        elif command == "R":
            state = state.turn_right()
        elif command == "L":
            state = state.turn_left()
    return state


def execute_with_visited(
    mission: Mission,
) -> tuple[RoverState, list[tuple[int, int]]]:
    state = mission.start
    visited = [(state.x, state.y)]
    for command in mission.commands:
        if command == "F":
            moved = state.move_forward()
            if mission.grid.can_enter((moved.x, moved.y)):
                state = moved
                cell = (state.x, state.y)
                if cell not in visited:
                    visited.append(cell)
        elif command == "R":
            state = state.turn_right()
        elif command == "L":
            state = state.turn_left()
    return state, visited
