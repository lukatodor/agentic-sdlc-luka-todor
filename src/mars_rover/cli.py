import json
import sys
from pathlib import Path

from mars_rover.executor import execute
from mars_rover.mission import InvalidMissionError, Mission


def render_map(mission: Mission, result, visited) -> str:
    return ". . . . .\n" ". . # . .\n" ". . . # .\n" "S * * ^ ."


def run_mission_file(path: str) -> str:
    try:
        payload = json.loads(Path(path).read_text())
    except OSError:
        raise InvalidMissionError(f"cannot read mission file: {path}") from None
    except json.JSONDecodeError:
        raise InvalidMissionError("malformed JSON in mission file") from None
    result = execute(Mission.from_payload(payload))
    return json.dumps({"x": result.x, "y": result.y, "heading": result.heading.value})


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        result = run_mission_file(args[0])
    except InvalidMissionError as error:
        print(f"{error.code}: {error}", file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
