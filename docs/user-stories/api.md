# API

Domain: **API** (HTTP API / API Gateway and Lambda Adapter)

## API-STORY-001: Submit a mission over HTTPS and receive the result

**Priority:** 🔴 Core
**Architecture:** `architecture/03-system-scope-and-context.md`, section [3.2](../../architecture/03-system-scope-and-context.md#32-technical-context); `architecture/05-building-block-view.md`, sections [5.1](../../architecture/05-building-block-view.md#51-level-1-containers) and [5.3](../../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `architecture/06-runtime-view.md`, section [6.1](../../architecture/06-runtime-view.md#61-execute-a-mission-over-https); [ADR-001](../../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws); [ADR-003](../../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT to submit a mission over HTTPS
SO THAT I receive the rover's final cell and heading as a JSON response

### API-STORY-001-S1: Submit the canonical mission and receive the final position

**GIVEN**
* The HTTP API is deployed
* A mission JSON body with map `width` 5, `height` 4, obstacles `[[2, 2], [3, 1]]`, start `x` 1, `y` 1, heading `N`, and commands `FFLFR`

**WHEN**
* The operator sends `POST` with that JSON body to the API endpoint

**THEN**
* The response status is `200`
* The response body is `{"x": 0, "y": 3, "heading": "N"}`

### API-STORY-001-S2: Submit a mission with no obstacles

**GIVEN**
* The HTTP API is deployed
* A mission JSON body with map `width` 5, `height` 4, obstacles `[]`, start `x` 1, `y` 1, heading `N`, and commands `FFRFF`

**WHEN**
* The operator sends `POST` with that JSON body to the API endpoint

**THEN**
* The response status is `200`
* The response body is `{"x": 3, "y": 3, "heading": "E"}`

---

## API-INFRA-001.1: Docker image builds

**Architecture:** `architecture/07-deployment-view.md`, section [7.3](../../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-001.1-S1: Build image with Lambda adapter code

**GIVEN**
* The Lambda adapter code is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## API-INFRA-001.2: Test suite runs in the container

**Architecture:** `architecture/07-deployment-view.md`, section [7.3](../../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-001.2-S1: Run Lambda adapter tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_lambda_adapter.py`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_lambda_adapter.py` pass
* The command exits with code 0

## API-INFRA-001.3: Dependencies install correctly

**Architecture:** `architecture/07-deployment-view.md`, section [7.3](../../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-001.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed for API-STORY-001 Lambda adapter handling

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## API-INFRA-001.4: Project structure supports pytest discovery

**Architecture:** `architecture/07-deployment-view.md`, section [7.3](../../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-001.4-S1: Pytest discovers Lambda adapter tests and imports mars_rover

**GIVEN**
* The repository contains `src/mars_rover/` and `tests/test_lambda_adapter.py`
* The `kata-tests` Docker image sets `PYTHONPATH=/app/src`

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* Pytest collects tests from `tests/test_lambda_adapter.py`
* Imports from `mars_rover` resolve without `ModuleNotFoundError`
* The command exits with code 0

---

## API-BE-001.1: Parse the API request and execute the mission

**Architecture:** `architecture/05-building-block-view.md`, sections [5.2](../../architecture/05-building-block-view.md#52-level-2-navigation-engine) and [5.3](../../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `architecture/06-runtime-view.md`, section [6.1](../../architecture/06-runtime-view.md#61-execute-a-mission-over-https); `architecture/03-system-scope-and-context.md`, section [3.2](../../architecture/03-system-scope-and-context.md#32-technical-context); [ADR-003](../../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### API-BE-001.1-S1: Lambda adapter maps the request to a mission and calls the engine

**GIVEN**
* An API Gateway proxy event whose body is `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The adapter builds a mission value with map width 5, height 4, obstacles `(2,2)` and `(3,1)`, start `(1,1)` heading `N`, and commands `FFLFR`
* The adapter calls `execute(mission)` and receives result cell `(0, 3)` with heading `N`

## API-BE-001.2: Format the engine result as an HTTP response

**Architecture:** `architecture/05-building-block-view.md`, section [5.3](../../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `architecture/06-runtime-view.md`, section [6.1](../../architecture/06-runtime-view.md#61-execute-a-mission-over-https); `architecture/03-system-scope-and-context.md`, section [3.2](../../architecture/03-system-scope-and-context.md#32-technical-context)

### API-BE-001.2-S1: Return status 200 with the result JSON body

**GIVEN**
* The engine returns result cell `(0, 3)` with heading `N` for a valid mission

**WHEN**
* The Lambda adapter formats the response

**THEN**
* The HTTP response status code is `200`
* The response body is `{"x": 0, "y": 3, "heading": "N"}`

---

## API-FE-001.1: Display the mission result to the HTTP client

**Architecture:** `architecture/03-system-scope-and-context.md`, section [3.2](../../architecture/03-system-scope-and-context.md#32-technical-context); `architecture/05-building-block-view.md`, section [5.1](../../architecture/05-building-block-view.md#51-level-1-containers)

The HTTP client is the user-facing interface for API stories.

### API-FE-001.1-S1: HTTP client receives the final position JSON

**GIVEN**
* A mission JSON body with map `width` 5, `height` 4, obstacles `[[2, 2], [3, 1]]`, start `x` 1, `y` 1, heading `N`, and commands `FFLFR`

**WHEN**
* The operator submits the mission with an HTTP client to `POST` the API endpoint

**THEN**
* The client receives HTTP status `200`
* The client receives response body `{"x": 0, "y": 3, "heading": "N"}`

---

## Implementation Order

1. API-INFRA-001.1, API-INFRA-001.2, API-INFRA-001.3, API-INFRA-001.4
2. API-BE-001.1, API-BE-001.2
3. API-FE-001.1
4. API-STORY-001 end to end (S1, S2)
