from mars_rover.mission import Mission
from mars_rover.rover import RoverState


def _apply_command(mission: Mission, state: RoverState, command: str) -> RoverState:
    if command == "F":
        moved = state.move_forward()
        if mission.grid.can_enter((moved.x, moved.y)):
            return moved
        return state
    if command == "R":
        return state.turn_right()
    return state.turn_left()


def execute(mission: Mission) -> RoverState:
    state = mission.start
    for command in mission.commands:
        state = _apply_command(mission, state, command)
    return state


def execute_with_visited(
    mission: Mission,
) -> tuple[RoverState, list[tuple[int, int]]]:
    state = mission.start
    visited = [(state.x, state.y)]
    for command in mission.commands:
        next_state = _apply_command(mission, state, command)
        if command == "F" and next_state != state:
            cell = (next_state.x, next_state.y)
            if cell not in visited:
                visited.append(cell)
        state = next_state
    return state, visited
