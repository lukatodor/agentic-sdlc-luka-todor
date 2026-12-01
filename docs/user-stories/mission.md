# Mission

Domain: **MISSION** (Mission Model: mission and result contract, validation)

## MISSION-STORY-001: Reject missions with a start cell or obstacles outside the map or a start cell on an obstacle

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, sections [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) and [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT invalid mission coordinates to be rejected before execution
SO THAT I receive a clear error instead of an incorrect rover result

### MISSION-STORY-001-S1: Start cell outside the map is rejected

**GIVEN**
* A mission with map `width` 5, `height` 4, obstacles `[]`, start `x` 5, `y` 1, heading `N`, and commands `F`

**WHEN**
* The mission is validated

**THEN**
* The mission is rejected with error code `INVALID_MISSION`
* The error message is `start cell (5, 1) is outside the 5x4 map`
* No engine execution occurs

### MISSION-STORY-001-S2: Start cell on an obstacle is rejected

**GIVEN**
* A mission with map `width` 5, `height` 4, obstacles `[[1, 1]]`, start `x` 1, `y` 1, heading `N`, and commands `F`

**WHEN**
* The mission is validated

**THEN**
* The mission is rejected with error code `INVALID_MISSION`
* The error message is `start cell (1, 1) is on an obstacle`
* No engine execution occurs

---

## MISSION-INFRA-001.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-001.1-S1: Build image with mission validation code

**GIVEN**
* The mission validation code is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## MISSION-INFRA-001.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-001.2-S1: Run mission validation tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_mission.py`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_mission.py` pass
* The command exits with code 0

## MISSION-INFRA-001.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-001.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed for MISSION-STORY-001 mission validation

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## MISSION-INFRA-001.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-001.4-S1: Pytest discovers mission tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/` and `tests/test_mission.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_mission.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

---

## MISSION-BE-001.1: Reject a start cell outside the map

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### MISSION-BE-001.1-S1: Start x equals map width is outside the map

**GIVEN**
* A mission value with map width 5, height 4, obstacles `[]`, start `(5, 1)` heading `N`, and commands `F`

**WHEN**
* The mission model validates the mission

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `start cell (5, 1) is outside the 5x4 map`

## MISSION-BE-001.2: Reject an obstacle outside the map

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### MISSION-BE-001.2-S1: Obstacle with negative coordinate is rejected

**GIVEN**
* A mission value with map width 5, height 4, obstacles `[(-1, 2)]`, start `(1, 1)` heading `N`, and commands `F`

**WHEN**
* The mission model validates the mission

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `obstacle (-1, 2) is outside the 5x4 map`

## MISSION-BE-001.3: Reject a start cell on an obstacle

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### MISSION-BE-001.3-S1: Start cell coincides with an obstacle

**GIVEN**
* A mission value with map width 5, height 4, obstacles `[(1, 1)]`, start `(1, 1)` heading `N`, and commands `F`

**WHEN**
* The mission model validates the mission

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `start cell (1, 1) is on an obstacle`

---

## MISSION-FE-001.1: Report invalid mission coordinates in the CLI

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling)

The CLI is the user-facing interface for mission validation feedback in local runs.

### MISSION-FE-001.1-S1: CLI rejects a mission whose start cell is outside the map

**GIVEN**
* A mission file with map `width` 5, `height` 4, obstacles `[]`, start `x` 5, `y` 1, heading `N`, and commands `F`

**WHEN**
* The operator runs the CLI with the path to that file

**THEN**
* stderr contains `INVALID_MISSION: start cell (5, 1) is outside the 5x4 map`
* The exit code is non-zero
* stdout is empty

---

## Implementation Order

1. No new INFRA (covered by NAV-INFRA-001.1, API-INFRA-001.1, and adapter monitoring)
2. MISSION-BE-001.1, MISSION-BE-001.2, MISSION-BE-001.3
3. MISSION-FE-001.1
4. MISSION-STORY-001 end to end (S1, S2)

---

## MISSION-STORY-002: Reject unknown commands and headings

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, sections [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) and [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT missions with unknown commands or headings to be rejected before execution
SO THAT I receive a clear error instead of a silently incorrect rover result

### MISSION-STORY-002-S1: Unknown command is rejected

**GIVEN**
* A mission with map `width` 5, `height` 4, obstacles `[]`, start `x` 1, `y` 1, heading `N`, and commands `FFX`

**WHEN**
* The mission is validated

**THEN**
* The mission is rejected with error code `INVALID_MISSION`
* The error message is `unknown command 'X' at index 2`
* No engine execution occurs

### MISSION-STORY-002-S2: Unknown heading is rejected

**GIVEN**
* A mission with map `width` 5, `height` 4, obstacles `[]`, start `x` 1, `y` 1, heading `Q`, and commands `F`

**WHEN**
* The mission is validated

**THEN**
* The mission is rejected with error code `INVALID_MISSION`
* The error message is `unknown heading 'Q'`
* No engine execution occurs

---

## MISSION-INFRA-002.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-002.1-S1: Build image with unknown command and heading validation code

**GIVEN**
* The mission validation code for unknown commands and headings is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## MISSION-INFRA-002.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-002.2-S1: Run unknown command and heading tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_mission.py` with cases for the unknown command `FFX` and the unknown heading `Q`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* All tests in `tests/test_mission.py` pass, including the unknown-command and unknown-heading rejection cases
* The command exits with code 0

## MISSION-INFRA-002.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-002.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed to run `tests/test_mission.py` for MISSION-STORY-002

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## MISSION-INFRA-002.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### MISSION-INFRA-002.4-S1: Pytest discovers mission tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/` and `tests/test_mission.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_mission.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

---

## MISSION-BE-002.1: Reject an unknown command

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### MISSION-BE-002.1-S1: Command outside F, L, R is rejected at its index

**GIVEN**
* A mission value with map width 5, height 4, obstacles `[]`, start `(1, 1)` heading `N`, and commands `FFX`

**WHEN**
* The mission model validates the mission

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `unknown command 'X' at index 2`

## MISSION-BE-002.2: Reject an unknown heading

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) (Mission Model); `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### MISSION-BE-002.2-S1: Heading outside N, E, S, W is rejected

**GIVEN**
* A mission value with map width 5, height 4, obstacles `[]`, start `(1, 1)` heading `Q`, and commands `F`

**WHEN**
* The mission model validates the mission

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `unknown heading 'Q'`

---

## MISSION-FE-002.1: Report an unknown command in the CLI

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (CLI Adapter); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling) (Error Handling)

The CLI is the user-facing interface for mission validation feedback in local runs.

### MISSION-FE-002.1-S1: CLI rejects a mission with an unknown command

**GIVEN**
* A mission file with map `width` 5, `height` 4, obstacles `[]`, start `x` 1, `y` 1, heading `N`, and commands `FFX`

**WHEN**
* The operator runs the CLI with the path to that file

**THEN**
* stderr contains exactly `INVALID_MISSION: unknown command 'X' at index 2`
* stdout is empty
* The exit code is non-zero

---

## Implementation Order

1. MISSION-INFRA-002.1, MISSION-INFRA-002.2, MISSION-INFRA-002.3, MISSION-INFRA-002.4
2. MISSION-BE-002.1, MISSION-BE-002.2
3. MISSION-FE-002.1
4. MISSION-STORY-002 end to end (S1, S2)
