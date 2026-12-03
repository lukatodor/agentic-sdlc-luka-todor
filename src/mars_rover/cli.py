import json
import sys
from pathlib import Path

from mars_rover.executor import execute
from mars_rover.mission import Mission


def run_mission_file(path: str) -> str:
    payload = json.loads(Path(path).read_text())
    result = execute(Mission.from_payload(payload))
    return json.dumps({"x": result.x, "y": result.y, "heading": result.heading.value})


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    print(run_mission_file(args[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
