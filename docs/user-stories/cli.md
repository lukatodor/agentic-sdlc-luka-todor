# CLI

Domain: **CLI** (CLI Adapter: mission file reader, result printer)

## CLI-STORY-001: Run a mission from a JSON file

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Mission input, Result output, Channels and boundaries); `docs/architecture/06-runtime-view.md`, section [6.2](../architecture/06-runtime-view.md#62-execute-a-mission-from-the-cli); `docs/architecture/08-cross-cutting-concepts.md`, section [8.6](../architecture/08-cross-cutting-concepts.md#86-testing-concepts); [ADR-001](../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws); [ADR-002](../architecture/09-architecture-decisions.md#adr-002-boundary-and-obstacle-stop-behavior); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT to run a mission from a JSON file
SO THAT I get the final cell and heading locally without an AWS deployment

### CLI-STORY-001-S1: Run the canonical mission with obstacles

**GIVEN**
* The mission file `mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* `F` moves `(1,1)` to `(1,2)` facing `N`; the next cell is not an obstacle
* `F` moves `(1,2)` to `(1,3)` facing `N`
* `L` turns the rover at `(1,3)` from `N` to `W`
* `F` moves `(1,3)` to `(0,3)` facing `W`
* `R` turns the rover at `(0,3)` from `W` to `N`
* stdout is exactly `{"x": 0, "y": 3, "heading": "N"}`
* stderr is empty
* The exit code is 0

### CLI-STORY-001-S2: Run a mission without obstacles

**GIVEN**
* The mission file `mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFRFF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* `F` moves `(1,1)` to `(1,2)` facing `N`
* `F` moves `(1,2)` to `(1,3)` facing `N`
* `R` turns the rover at `(1,3)` from `N` to `E`
* `F` moves `(1,3)` to `(2,3)` facing `E`
* `F` moves `(2,3)` to `(3,3)` facing `E`
* stdout is exactly `{"x": 3, "y": 3, "heading": "E"}`
* stderr is empty
* The exit code is 0

### CLI-STORY-001-S3: Run a mission with a blocked forward move

**GIVEN**
* The mission file `mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[[1,2]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* The first `F` is blocked by the obstacle at `(1,2)`; the state stays `(1,1)` facing `N`
* The second `F` is blocked by the obstacle at `(1,2)`; the state stays `(1,1)` facing `N`
* `R` turns the rover at `(1,1)` from `N` to `E`
* stdout is exactly `{"x": 1, "y": 1, "heading": "E"}`
* stderr is empty
* The exit code is 0

---

## CLI-INFRA-001.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-001.1-S1: Build image with the CLI adapter code

**GIVEN**
* The CLI adapter code is present in `src/mars_rover/` (`cli.py`, `mission.py`, `executor.py`)
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## CLI-INFRA-001.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-001.2-S1: Run mission file tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_cli.py` with cases for CLI-STORY-001-S1, S2 and S3

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_cli.py` pass
* The command exits with code 0

## CLI-INFRA-001.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-001.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed to run `tests/test_cli.py` for CLI-STORY-001

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## CLI-INFRA-001.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-001.4-S1: Pytest discovers CLI tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/` and `tests/test_cli.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_cli.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

## CLI-INFRA-001.5: docker run demonstrates the kata

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-001.5-S1: Full test run gates the example mission demo

**GIVEN**
* The example mission `examples/mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}` (the canonical mission from `docs/architecture/03-system-scope-and-context.md`, section 3.2)
* The image entrypoint runs the pytest suite first and the example mission only after the suite passes

**WHEN**
* The operator runs `docker build -t kata-tests . && docker run --rm kata-tests`

**THEN**
* The container runs the full pytest suite first
* All tests pass, so the CLI runs `examples/mission.json`
* stdout ends with `{"x": 0, "y": 3, "heading": "N"}`
* The exit code is 0
* If the tests fail, the exit code is non-zero and the example mission is not run

---

## CLI-BE-001.1: Read and parse the mission file into a mission value

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter: mission-file reader); `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/06-runtime-view.md`, section [6.2](../architecture/06-runtime-view.md#62-execute-a-mission-from-the-cli); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### CLI-BE-001.1-S1: Mission file payload becomes domain values

**GIVEN**
* A file whose content is `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* `run_mission_file(path)` reads that file and builds the mission value

**THEN**
* The mission value has map width 5, height 4 and obstacles `(2,2)` and `(3,1)`
* The mission value has start cell `(1,1)`, heading `N` and commands `FFLFR`
* `execute(mission)` is called exactly once with that mission value

## CLI-BE-001.2: Format the engine result as the CLI result string

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Result output); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### CLI-BE-001.2-S1: Result cell and heading produce the contract JSON

**GIVEN**
* The engine returns the result cell `(0, 3)` with heading `N`

**WHEN**
* `run_mission_file(path)` formats the engine result

**THEN**
* The returned string is exactly `{"x": 0, "y": 3, "heading": "N"}`
* No trace, obstacle list or command history is present in the string

## CLI-BE-001.3: Print the result to stdout and return exit code 0

**Architecture:** `docs/architecture/06-runtime-view.md`, section [6.2](../architecture/06-runtime-view.md#62-execute-a-mission-from-the-cli); `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring)

### CLI-BE-001.3-S1: Successful run writes one stdout line and nothing to stderr

**GIVEN**
* A valid mission file at `mission.json`
* `run_mission_file("mission.json")` returns `{"x": 3, "y": 3, "heading": "E"}`

**WHEN**
* `main(["mission.json"])` is called

**THEN**
* stdout receives exactly one line: `{"x": 3, "y": 3, "heading": "E"}`
* stderr is empty
* `main` returns 0

---

## CLI-FE-001.1: Show the final position to the operator

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter: result printer); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Result output); `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring)

The CLI is the user-facing interface for local runs.

### CLI-FE-001.1-S1: Operator sees the canonical result JSON

**GIVEN**
* The mission file `mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* The terminal shows exactly `{"x": 0, "y": 3, "heading": "N"}` on stdout
* No diagnostic text appears on stderr
* The command exits with code 0

### CLI-FE-001.1-S2: Operator sees the result after a blocked move

**GIVEN**
* The mission file `mission.json` contains `{"map":{"width":5,"height":4,"obstacles":[[1,2]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* The terminal shows exactly `{"x": 1, "y": 1, "heading": "E"}` on stdout
* No diagnostic text appears on stderr
* The command exits with code 0

---

## Implementation Order

1. CLI-INFRA-001.1, CLI-INFRA-001.2, CLI-INFRA-001.3, CLI-INFRA-001.4, CLI-INFRA-001.5
2. CLI-BE-001.1, CLI-BE-001.2, CLI-BE-001.3
3. CLI-FE-001.1
4. CLI-STORY-001 end to end (S1, S2, S3)

---

## CLI-STORY-002: Report invalid mission files with an error message and a non-zero exit code

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/08-cross-cutting-concepts.md`, sections [8.1](../architecture/08-cross-cutting-concepts.md#81-validation), [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling) and [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring); `docs/architecture/10-quality-requirements.md`, section [10.2](../architecture/10-quality-requirements.md#102-quality-scenarios) (Q3); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT an invalid mission file to be rejected with a clear message on stderr
SO THAT I never mistake a partial or incorrect result for a successful run

### CLI-STORY-002-S1: Malformed JSON in the mission file is rejected

**GIVEN**
* The mission file `mission.json` contains exactly `{`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: malformed JSON in mission file`
* stdout is empty
* The exit code is non-zero
* No result JSON is printed

### CLI-STORY-002-S2: Missing required field is rejected

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"}}` and has no `commands` field

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: missing field 'commands'`
* stdout is empty
* The exit code is non-zero

### CLI-STORY-002-S3: Unknown command is rejected by the CLI

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: unknown command 'X' at index 2`
* stdout is empty
* The exit code is non-zero
* The engine executes no command, including the leading `FF`

### CLI-STORY-002-S4: Unknown heading is rejected by the CLI

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"Q"},"commands":"F"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: unknown heading 'Q'`
* stdout is empty
* The exit code is non-zero

### CLI-STORY-002-S5: Start cell outside the map is rejected by the CLI

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":5,"y":1,"heading":"N"},"commands":"F"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: start cell (5, 1) is outside the 5x4 map`
* stdout is empty
* The exit code is non-zero

---

## CLI-INFRA-002.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-002.1-S1: Build image with CLI validation code

**GIVEN**
* The CLI validation and error-reporting code is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## CLI-INFRA-002.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-002.2-S1: Run invalid mission file tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_cli.py` with cases for malformed JSON, missing fields and invalid mission values

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_cli.py` pass, including the CLI-STORY-002 rejection cases
* The command exits with code 0

## CLI-INFRA-002.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-002.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed to run `tests/test_cli.py` for CLI-STORY-002

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## CLI-INFRA-002.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-002.4-S1: Pytest discovers invalid-file tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/` and `tests/test_cli.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_cli.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

---

## CLI-BE-002.1: Reject malformed JSON before calling the engine

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) (Adapter transport validation); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling)

### CLI-BE-002.1-S1: File content `{` produces an INVALID_MISSION error

**GIVEN**
* A mission file whose content is exactly `{`

**WHEN**
* The CLI adapter parses the file before building a mission value

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `malformed JSON in mission file`
* `execute(mission)` is not called

## CLI-BE-002.2: Reject a payload with a missing required field

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) (Adapter transport validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### CLI-BE-002.2-S1: Absent commands field is reported by name

**GIVEN**
* A parsed payload `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"}}` with no `commands` field

**WHEN**
* The CLI adapter checks the required fields of the payload

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `missing field 'commands'`
* `execute(mission)` is not called

## CLI-BE-002.3: Map a mission model error to a CLI error message

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) (Shared mission model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### CLI-BE-002.3-S1: Unknown command error keeps its index

**GIVEN**
* The shared mission model rejects commands `FFX` with the message `unknown command 'X' at index 2`

**WHEN**
* The CLI adapter translates that rejection into its transport result

**THEN**
* The CLI error line is `INVALID_MISSION: unknown command 'X' at index 2`
* The adapter writes no result JSON to stdout
* The adapter returns a non-zero exit code

## CLI-BE-002.4: Reject an unreadable mission file

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling)

### CLI-BE-002.4-S1: Missing or directory mission path produces one INVALID_MISSION line on stderr

**GIVEN**
* The mission path passed to the CLI does not exist, or points to a directory instead of a file

**WHEN**
* The operator runs `python -m mars_rover.cli <path>`

**THEN**
* stderr contains exactly one line, starting with `INVALID_MISSION: cannot read mission file`
* No traceback is printed
* stdout is empty
* The exit code is non-zero

---

## CLI-FE-002.1: Show a malformed-file error to the operator

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling)

### CLI-FE-002.1-S1: Terminal shows the INVALID_MISSION line only on stderr

**GIVEN**
* The mission file `mission.json` contains exactly `{`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* The terminal shows `INVALID_MISSION: malformed JSON in mission file` on stderr
* stdout is empty
* The command exits with a non-zero code

## CLI-FE-002.2: Show an unknown-command error to the operator

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring)

### CLI-FE-002.2-S1: Terminal shows the unknown-command message and no result

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The operator runs `python -m mars_rover.cli mission.json`

**THEN**
* The terminal shows `INVALID_MISSION: unknown command 'X' at index 2` on stderr
* stdout is empty
* The command exits with a non-zero code

---

## Implementation Order

1. CLI-INFRA-002.1, CLI-INFRA-002.2, CLI-INFRA-002.3, CLI-INFRA-002.4
2. CLI-BE-002.1, CLI-BE-002.2, CLI-BE-002.3, CLI-BE-002.4
3. CLI-FE-002.1, CLI-FE-002.2
4. CLI-STORY-002 end to end (S1, S2, S3, S4, S5)

---

## CLI-STORY-003: Show the mission on a map

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, sections [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter) and [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Mission input, Result output); `docs/architecture/06-runtime-view.md`, section [6.2](../architecture/06-runtime-view.md#62-execute-a-mission-from-the-cli); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

AS A mission operator
I WANT an optional `--show` flag that prints an ASCII map of the mission before the result JSON
SO THAT I can see the rover's trajectory and blocked moves while keeping the machine-readable result line unchanged

### CLI-STORY-003-S1: Show the canonical mission on a map

**GIVEN**
* The mission file `examples/maze.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]}, "start": {"x": 0, "y": 0, "heading": "E"}, "commands": "FFFLFF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/maze.json`

**THEN**
* `F` moves `(0,0)` to `(1,0)` facing `E`
* `F` moves `(1,0)` to `(2,0)` facing `E`
* `F` moves `(2,0)` to `(3,0)` facing `E`
* `L` turns the rover at `(3,0)` from `E` to `N`
* The next `F` is blocked by the obstacle at `(3,1)`; the rover stays at `(3,0)` facing `N`
* The last `F` is blocked by the same obstacle; the rover stays at `(3,0)` facing `N`
* stdout is exactly the following block: a map, one empty line, then the result JSON on the final line

```
. . . . .
. . # . .
. . . # .
S * * ^ .

{"x": 3, "y": 0, "heading": "N"}
```

* stderr is empty
* The exit code is 0

### CLI-STORY-003-S2: Show a blocked move and the resumed path on a map

**GIVEN**
* The mission file `examples/blocked.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[1, 2]]}, "start": {"x": 1, "y": 1, "heading": "N"}, "commands": "FRF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/blocked.json`

**THEN**
* `F` is blocked by the obstacle at `(1,2)`; the rover stays at `(1,1)` facing `N`
* `R` turns the rover at `(1,1)` from `N` to `E`
* `F` moves `(1,1)` to `(2,1)` facing `E`
* stdout is exactly the following block: a map, one empty line, then the result JSON on the final line

```
. . . . .
. # . . .
. S > . .
. . . . .

{"x": 2, "y": 1, "heading": "E"}
```

* stderr is empty
* The exit code is 0

### CLI-STORY-003-S3: Show a closed trajectory where the final arrow wins

**GIVEN**
* The mission file `examples/square.json` contains `{"map": {"width": 5, "height": 4, "obstacles": []}, "start": {"x": 1, "y": 1, "heading": "N"}, "commands": "FFRFFRFFRFFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/square.json`

**THEN**
* The rover visits `(1,1)`, `(1,2)`, `(1,3)`, `(2,3)`, `(3,3)`, `(3,2)`, `(3,1)`, `(2,1)` and returns to `(1,1)` facing `N`
* The final cell `(1,1)` shows `^`, which wins over both the start symbol `S` and the visited symbol `*`
* stdout is exactly the following block: a map, one empty line, then the result JSON on the final line

```
. * * * .
. * . * .
. ^ * * .
. . . . .

{"x": 1, "y": 1, "heading": "N"}
```

* stderr is empty
* The exit code is 0

### CLI-STORY-003-S4: An invalid mission with --show prints no map

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show mission.json`

**THEN**
* stderr is exactly `INVALID_MISSION: unknown command 'X' at index 2`
* stdout is empty; no map and no result JSON are printed
* The exit code is non-zero

### CLI-STORY-003-S5: Without --show the output is exactly as before

**GIVEN**
* The mission file `examples/maze.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]}, "start": {"x": 0, "y": 0, "heading": "E"}, "commands": "FFFLFF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli examples/maze.json` without `--show`

**THEN**
* stdout is exactly one line: `{"x": 3, "y": 0, "heading": "N"}`
* No map line and no empty line are printed
* stderr is empty
* The exit code is 0

---

## CLI-INFRA-003.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-003.1-S1: Build image with the map rendering code

**GIVEN**
* The visited-cell and map rendering code for CLI-STORY-003 is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## CLI-INFRA-003.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-003.2-S1: Run map rendering and --show tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_cli.py` and `tests/test_render.py` with cases for the `examples/maze.json`, `examples/blocked.json` and `examples/square.json` maps and for the invalid `--show` case

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_cli.py` and `tests/test_render.py` pass, including the CLI-STORY-003 map and `--show` cases
* The command exits with code 0

## CLI-INFRA-003.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-003.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed for CLI-STORY-003 map rendering (the renderer uses only the standard library)

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## CLI-INFRA-003.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### CLI-INFRA-003.4-S1: Pytest discovers map rendering tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/`, `tests/test_cli.py` and `tests/test_render.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_cli.py` and `tests/test_render.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

---

## CLI-BE-003.1: Expose the visited cells from the engine

**Architecture:** `docs/architecture/05-building-block-view.md`, sections [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Command Executor, Grid Rules, Rover State) and [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); [ADR-002](../architecture/09-architecture-decisions.md#adr-002-boundary-and-obstacle-stop-behavior); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

The engine exposes an internal variant that also returns the visited cells; the plain `execute(mission)` result stays unchanged (ADR-003).

### CLI-BE-003.1-S1: Visited cells include the start cell and each entered cell

**GIVEN**
* A mission value with map width 5, height 4, obstacles `(2,2)` and `(3,1)`, start `(0,0)` heading `E`, and commands `FFFLFF`

**WHEN**
* `execute_with_visited(mission)` is called

**THEN**
* The visited cells, in visit order with duplicates removed, are `(0,0)`, `(1,0)`, `(2,0)` and `(3,0)`
* The result value is cell `(3,0)` with heading `N`
* `execute(mission)` for the same mission returns cell `(3,0)` with heading `N` and carries no visited cells (ADR-003 unchanged)

### CLI-BE-003.1-S2: A blocked forward move adds no visited cell

**GIVEN**
* A mission value with map width 5, height 4, obstacle `(1,2)`, start `(1,1)` heading `N`, and commands `FRF`

**WHEN**
* `execute_with_visited(mission)` is called

**THEN**
* The visited cells, in visit order with duplicates removed, are `(1,1)` and `(2,1)`
* The first `F`, blocked by the obstacle at `(1,2)`, adds no cell
* The result value is cell `(2,1)` with heading `E`

---

## CLI-BE-003.2: Render the visited cells as an ASCII map

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Mission input, Result output); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

`render_map(mission, result, visited)` returns the rows joined by `\n`: rows run from `height - 1` down to `0`, cells are separated by one space, `.` is empty, `#` is an obstacle, `S` is the start cell and `*` is a visited cell. The final cell shows `^` for `N`, `>` for `E`, `v` for `S` or `<` for `W`, and that arrow wins over every other symbol.

### CLI-BE-003.2-S1: Rows run from the highest y to y=0

**GIVEN**
* A mission value with map width 5, height 4, obstacles `(2,2)` and `(3,1)`, start `(0,0)` heading `E`
* A result cell `(3,0)` with heading `N` and visited cells `(0,0)`, `(1,0)`, `(2,0)`, `(3,0)`

**WHEN**
* `render_map(mission, result, visited)` is called

**THEN**
* It returns exactly the following text, with `#` at `(2,2)` and `(3,1)`, `S` at `(0,0)`, `*` at `(1,0)` and `(2,0)`, and `^` at `(3,0)`

```
. . . . .
. . # . .
. . . # .
S * * ^ .
```

### CLI-BE-003.2-S2: A blocked move renders as the unchanged start cell

**GIVEN**
* A mission value with map width 5, height 4, obstacle `(1,2)`, start `(1,1)` heading `N`
* A result cell `(2,1)` with heading `E` and visited cells `(1,1)`, `(2,1)`

**WHEN**
* `render_map(mission, result, visited)` is called

**THEN**
* It returns exactly the following text, with `#` at `(1,2)`, `S` at `(1,1)`, and `>` at `(2,1)`

```
. . . . .
. # . . .
. S > . .
. . . . .
```

### CLI-BE-003.2-S3: The final heading arrow wins over S and visited symbols

**GIVEN**
* A mission value with map width 5, height 4, no obstacles, start `(1,1)` heading `N`
* A result cell `(1,1)` with heading `N` and visited cells `(1,1)`, `(1,2)`, `(1,3)`, `(2,3)`, `(3,3)`, `(3,2)`, `(3,1)`, `(2,1)`

**WHEN**
* `render_map(mission, result, visited)` is called

**THEN**
* It returns exactly the following text, where `^` at `(1,1)` replaces both the start `S` and the visited `*`

```
. * * * .
. * . * .
. ^ * * .
. . . . .
```

---

## CLI-FE-003.1: Show the map before the JSON result with --show

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter: result printer); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Result output); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

The CLI is the user-facing interface: with `--show` the operator sees the map, one empty line and then the unchanged result JSON.

### CLI-FE-003.1-S1: Operator sees the canonical map and result

**GIVEN**
* The mission file `examples/maze.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]}, "start": {"x": 0, "y": 0, "heading": "E"}, "commands": "FFFLFF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/maze.json`

**THEN**
* The terminal shows exactly the following block on stdout

```
. . . . .
. . # . .
. . . # .
S * * ^ .

{"x": 3, "y": 0, "heading": "N"}
```

* No diagnostic text appears on stderr
* The command exits with code 0

### CLI-FE-003.1-S2: Operator sees a blocked move on the map

**GIVEN**
* The mission file `examples/blocked.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[1, 2]]}, "start": {"x": 1, "y": 1, "heading": "N"}, "commands": "FRF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/blocked.json`

**THEN**
* The terminal shows exactly the following block on stdout

```
. . . . .
. # . . .
. S > . .
. . . . .

{"x": 2, "y": 1, "heading": "E"}
```

* No diagnostic text appears on stderr
* The command exits with code 0

### CLI-FE-003.1-S3: Operator sees a closed trajectory on the map

**GIVEN**
* The mission file `examples/square.json` contains `{"map": {"width": 5, "height": 4, "obstacles": []}, "start": {"x": 1, "y": 1, "heading": "N"}, "commands": "FFRFFRFFRFFR"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show examples/square.json`

**THEN**
* The terminal shows exactly the following block on stdout

```
. * * * .
. * . * .
. ^ * * .
. . . . .

{"x": 1, "y": 1, "heading": "N"}
```

* No diagnostic text appears on stderr
* The command exits with code 0

## CLI-FE-003.2: Keep the default output unchanged without --show

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter: result printer); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Result output); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

### CLI-FE-003.2-S1: Operator sees only the result JSON when --show is omitted

**GIVEN**
* The mission file `examples/maze.json` contains `{"map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]}, "start": {"x": 0, "y": 0, "heading": "E"}, "commands": "FFFLFF"}`

**WHEN**
* The operator runs `python -m mars_rover.cli examples/maze.json`

**THEN**
* The terminal shows exactly `{"x": 3, "y": 0, "heading": "N"}` on stdout
* No map line and no empty line are printed
* No diagnostic text appears on stderr
* The command exits with code 0

## CLI-FE-003.3: Suppress the map for an invalid mission with --show

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); [ADR-005](../architecture/09-architecture-decisions.md#adr-005-optional-cli-map-rendering)

### CLI-FE-003.3-S1: Operator sees only the INVALID_MISSION line and no map

**GIVEN**
* The mission file `mission.json` contains exactly `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The operator runs `python -m mars_rover.cli --show mission.json`

**THEN**
* The terminal shows `INVALID_MISSION: unknown command 'X' at index 2` on stderr
* stdout is empty; no map and no result JSON appear
* The command exits with a non-zero code

---

## Implementation Order

1. CLI-INFRA-003.1, CLI-INFRA-003.2, CLI-INFRA-003.3, CLI-INFRA-003.4
2. CLI-BE-003.1, CLI-BE-003.2
3. CLI-FE-003.1, CLI-FE-003.2, CLI-FE-003.3
4. CLI-STORY-003 end to end (S1, S2, S3, S4, S5)
