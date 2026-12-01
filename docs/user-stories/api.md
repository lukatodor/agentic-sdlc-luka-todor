# API

Domain: **API** (HTTP API / API Gateway and Lambda Adapter)

## API-STORY-001: Submit a mission over HTTPS and receive the result

**Priority:** 🔴 Core
**Architecture:** `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context); `docs/architecture/05-building-block-view.md`, sections [5.1](../architecture/05-building-block-view.md#51-level-1-containers) and [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/06-runtime-view.md`, section [6.1](../architecture/06-runtime-view.md#61-execute-a-mission-over-https); [ADR-001](../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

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

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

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

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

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

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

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

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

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

**Architecture:** `docs/architecture/05-building-block-view.md`, sections [5.2](../architecture/05-building-block-view.md#52-level-2-navigation-engine) and [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/06-runtime-view.md`, section [6.1](../architecture/06-runtime-view.md#61-execute-a-mission-over-https); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### API-BE-001.1-S1: Lambda adapter maps the request to a mission and calls the engine

**GIVEN**
* An API Gateway proxy event whose body is `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The adapter builds a mission value with map width 5, height 4, obstacles `(2,2)` and `(3,1)`, start `(1,1)` heading `N`, and commands `FFLFR`
* The adapter calls `execute(mission)` and receives result cell `(0, 3)` with heading `N`

## API-BE-001.2: Format the engine result as an HTTP response

**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/06-runtime-view.md`, section [6.1](../architecture/06-runtime-view.md#61-execute-a-mission-over-https); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context)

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

**Architecture:** `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context); `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers)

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

---

## API-STORY-002: Return a clear HTTP error for invalid requests

**Priority:** Supporting
**Architecture:** `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (Lambda Adapter); `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); `docs/architecture/06-runtime-view.md`, section [6.1](../architecture/06-runtime-view.md#61-execute-a-mission-over-https); `docs/architecture/08-cross-cutting-concepts.md`, sections [8.1](../architecture/08-cross-cutting-concepts.md#81-validation), [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling) and [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring); `docs/architecture/10-quality-requirements.md`, section [10.2](../architecture/10-quality-requirements.md#102-quality-scenarios) (Q3); [ADR-001](../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

AS A mission operator
I WANT an invalid mission request to return HTTP 400 with a structured error
SO THAT I know why the mission was rejected and receive no partial result

### API-STORY-002-S1: Unknown command returns a 400 error

**GIVEN**
* The HTTP API is deployed
* A proxy event whose body is `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The response status is `400`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "unknown command 'X' at index 2"}}`
* The body contains no `x`, `y` or `heading` field
* The engine executes no command, including the leading `FF`

### API-STORY-002-S2: Unknown heading returns a 400 error

**GIVEN**
* A proxy event whose body is `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"Q"},"commands":"F"}`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The response status is `400`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "unknown heading 'Q'"}}`

### API-STORY-002-S3: Malformed JSON returns a 400 error

**GIVEN**
* A proxy event whose body is exactly `{`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The response status is `400`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "malformed JSON in request body"}}`

### API-STORY-002-S4: Missing required field returns a 400 error

**GIVEN**
* A proxy event whose body is `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"}}` with no `commands` field

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The response status is `400`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "missing field 'commands'"}}`

---

## API-INFRA-002.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-002.1-S1: Build image with Lambda validation code

**GIVEN**
* The Lambda adapter validation and error-formatting code is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## API-INFRA-002.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-002.2-S1: Run invalid request tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_lambda_adapter.py` with cases for malformed JSON, missing fields and invalid mission values

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_lambda_adapter.py` pass, including the API-STORY-002 400-response cases
* The command exits with code 0

## API-INFRA-002.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-002.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed to run `tests/test_lambda_adapter.py` for API-STORY-002

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## API-INFRA-002.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-002.4-S1: Pytest discovers Lambda error tests and imports mars_rover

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

## API-BE-002.1: Reject malformed request JSON before calling the engine

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) (Adapter transport validation); `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (Lambda Adapter); `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks)

### API-BE-002.1-S1: Body `{` produces a validation error and no engine call

**GIVEN**
* An API Gateway proxy event whose `body` is exactly `{`

**WHEN**
* The Lambda adapter parses the request body

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `malformed JSON in request body`
* `execute(mission)` is not called

## API-BE-002.2: Reject a request payload with a missing required field

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.1](../architecture/08-cross-cutting-concepts.md#81-validation) (Adapter transport validation); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### API-BE-002.2-S1: Absent commands field is reported by name

**GIVEN**
* A proxy event whose body parses to `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"}}` with no `commands` field

**WHEN**
* The Lambda adapter checks the required fields of the payload

**THEN**
* Validation fails with error code `INVALID_MISSION`
* The error message is `missing field 'commands'`
* `execute(mission)` is not called

## API-BE-002.3: Format a mission model rejection as HTTP 400

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling); `docs/architecture/05-building-block-view.md`, section [5.3](../architecture/05-building-block-view.md#53-interfaces-between-building-blocks); [ADR-003](../architecture/09-architecture-decisions.md#adr-003-mission-and-result-json-contract)

### API-BE-002.3-S1: Unknown command error becomes the INVALID_MISSION body

**GIVEN**
* The shared mission model rejects commands `FFX` with the message `unknown command 'X' at index 2`

**WHEN**
* The Lambda adapter formats the error response

**THEN**
* The response status code is `400`
* The response headers are `{"Content-Type": "application/json"}`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "unknown command 'X' at index 2"}}`
* The body contains no result cell or heading

## API-BE-002.4: Log the rejection with its reason and request identifier

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring); `docs/architecture/07-deployment-view.md`, section [7.2](../architecture/07-deployment-view.md#72-aws-environment)

### API-BE-002.4-S1: Rejected mission emits one rejection log record

**GIVEN**
* A proxy event with `requestContext.awsRequestId` `req-123` and body `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The Lambda adapter rejects the mission

**THEN**
* The standard logger emits one record with level `WARNING` and message `mission rejected request_id=req-123 reason=unknown command 'X' at index 2`
* No log record contains the full command string `FFX`, credentials or the full mission payload
* The response status code is `400`

---

## API-FE-002.1: Display the error to the HTTP client

**Architecture:** `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Channels and boundaries); `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling)

The HTTP client is the user-facing interface for API stories.

### API-FE-002.1-S1: Client receives status 400 and the INVALID_MISSION body

**GIVEN**
* A mission JSON body with map `width` 5, `height` 4, obstacles `[]`, start `x` 1, `y` 1, heading `N`, and commands `FFX`

**WHEN**
* The operator submits the body to `POST` the API endpoint

**THEN**
* The client receives HTTP status `400`
* The client receives response body exactly `{"error": {"code": "INVALID_MISSION", "message": "unknown command 'X' at index 2"}}`
* The client receives no result JSON with `x`, `y` or `heading`

---

## Implementation Order

1. API-INFRA-002.1, API-INFRA-002.2, API-INFRA-002.3, API-INFRA-002.4
2. API-BE-002.1, API-BE-002.2, API-BE-002.3, API-BE-002.4
3. API-FE-002.1
4. API-STORY-002 end to end (S1, S2, S3, S4)

---

## API-STORY-003: Monitor API errors and latency

**Priority:** Supporting
**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring); `docs/architecture/07-deployment-view.md`, section [7.2](../architecture/07-deployment-view.md#72-aws-environment) (CloudWatch Logs); `docs/architecture/10-quality-requirements.md`, section [10.2](../architecture/10-quality-requirements.md#102-quality-scenarios) (Q7); `docs/architecture/06-runtime-view.md`, section [6.4](../architecture/06-runtime-view.md#64-runtime-characteristics); `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (Lambda Adapter); [ADR-001](../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws)

AS A mission operator
I WANT API rejections, failures and warm response times to be observable
SO THAT I can identify invalid missions and detect latency regressions

### API-STORY-003-S1: A rejected mission is visible in the Lambda log group

**GIVEN**
* The HTTP API is deployed with a CloudWatch log group for the Lambda function
* A proxy event with `requestContext.awsRequestId` `req-123` and body `{"map":{"width":5,"height":4,"obstacles":[]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFX"}`

**WHEN**
* The operator sends `POST` with that body to the API endpoint

**THEN**
* The response status is `400`
* The response body is exactly `{"error": {"code": "INVALID_MISSION", "message": "unknown command 'X' at index 2"}}`
* The log group contains the line `mission rejected request_id=req-123 reason=unknown command 'X' at index 2`
* No log line contains the full command string `FFX`, a credential or the full mission payload

### API-STORY-003-S2: A warm mission response is under 500 ms

**GIVEN**
* The HTTP API is deployed and its Lambda execution environment is already warm
* A proxy event with `requestContext.awsRequestId` `req-warm-1` and body `{"map":{"width":100,"height":100,"obstacles":[]},"start":{"x":0,"y":0,"heading":"N"},"commands":"<99 F characters followed by R>"}`

**WHEN**
* The operator sends `POST` with that 100-command body to the API endpoint

**THEN**
* The 99 `F` commands move the rover from `(0,0)` to `(0,99)` facing `N`; cell `y=99` is the last row of the `100x100` map
* The final `R` turns the rover at `(0,99)` from `N` to `E`
* The response status is `200`
* The response body is exactly `{"x": 0, "y": 99, "heading": "E"}`
* The elapsed time from request to response is under 500 ms, excluding any cold start
* The log group contains the line `mission accepted request_id=req-warm-1`

---

## API-INFRA-003.1: Docker image builds

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-003.1-S1: Build image with adapter logging code

**GIVEN**
* The Lambda adapter logging code is present in `src/mars_rover/`
* The repository contains the `Dockerfile`

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The command exits with code 0
* A Docker image tagged `kata-tests` is available locally

## API-INFRA-003.2: Test suite runs in the container

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-003.2-S1: Run logging and latency tests in the container

**GIVEN**
* The `kata-tests` Docker image has been built successfully
* The repository contains `tests/test_lambda_adapter.py` with cases for accepted, rejected and failed handling and for the warm-path result

**WHEN**
* The operator runs `docker run --rm kata-tests`

**THEN**
* The container runs `pytest tests/ -v --tb=short`
* Tests in `tests/test_lambda_adapter.py` pass, including the log-record and 100-command result cases
* The command exits with code 0

## API-INFRA-003.3: Dependencies install correctly

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-003.3-S1: Pinned pytest installs during image build

**GIVEN**
* `requirements.txt` contains `pytest==8.3.4`
* No new dependency is needed to run `tests/test_lambda_adapter.py` for API-STORY-003

**WHEN**
* The operator runs `docker build -t kata-tests .` from the repository root

**THEN**
* The build executes `pip install --no-cache-dir -r requirements.txt`
* `pytest==8.3.4` is installed in the image
* The command exits with code 0

## API-INFRA-003.4: Project structure supports pytest discovery

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.3](../architecture/07-deployment-view.md#73-local-environment); [ADR-004](../architecture/09-architecture-decisions.md#adr-004-local-docker-as-the-build-and-test-environment-for-the-kata)

### API-INFRA-003.4-S1: Pytest discovers logging tests and imports mars_rover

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

## API-BE-003.1: Log an accepted mission with its request identifier

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring); `docs/architecture/05-building-block-view.md`, section [5.1](../architecture/05-building-block-view.md#51-level-1-containers) (Lambda Adapter)

### API-BE-003.1-S1: Accepted mission emits one INFO record

**GIVEN**
* A proxy event with `requestContext.awsRequestId` `req-accept-1` and body `{"map":{"width":5,"height":4,"obstacles":[[2,2],[3,1]]},"start":{"x":1,"y":1,"heading":"N"},"commands":"FFLFR"}`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The standard logger emits one record with level `INFO` and message `mission accepted request_id=req-accept-1`
* No log record contains the string `FFLFR`, credentials or the map payload
* The response status code is `200` and the body is `{"x": 0, "y": 3, "heading": "N"}`

## API-BE-003.2: Log an unexpected failure without a stack trace

**Architecture:** `docs/architecture/08-cross-cutting-concepts.md`, section [8.2](../architecture/08-cross-cutting-concepts.md#82-error-handling) (Unexpected failure); `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring)

### API-BE-003.2-S1: Null request body produces a generic 500 error and one ERROR record

**GIVEN**
* A proxy event with `requestContext.awsRequestId` `req-fail-1` and body `null`

**WHEN**
* The Lambda adapter handles the event

**THEN**
* The standard logger emits one record with level `ERROR` and message `mission failed request_id=req-fail-1 reason=internal server error`
* The response status code is `500`
* The response body is exactly `{"error": {"code": "INTERNAL_ERROR", "message": "internal server error"}}`
* Neither the response body nor the log record contains `Traceback`, a mission payload or credentials

## API-BE-003.3: Keep a warm 100-command mission under the latency budget

**Architecture:** `docs/architecture/10-quality-requirements.md`, section [10.2](../architecture/10-quality-requirements.md#102-quality-scenarios) (Q7); `docs/architecture/06-runtime-view.md`, section [6.4](../architecture/06-runtime-view.md#64-runtime-characteristics); [ADR-001](../architecture/09-architecture-decisions.md#adr-001-serverless-python-stack-on-aws)

### API-BE-003.3-S1: Warm handler returns the boundary result within 500 ms

**GIVEN**
* A warm Lambda execution environment
* A proxy event with body `{"map":{"width":100,"height":100,"obstacles":[]},"start":{"x":0,"y":0,"heading":"N"},"commands":"<99 F characters followed by R>"}`

**WHEN**
* `handler(event, context)` is called

**THEN**
* The 99 `F` commands put the rover at `(0,99)` facing `N`; the 100th command `R` puts it at `(0,99)` facing `E`
* The response status code is `200`
* The response body is exactly `{"x": 0, "y": 99, "heading": "E"}`
* The measured handler duration is under 500 ms

---

## API-FE-003.1: Show rejection records to the operator

**Architecture:** `docs/architecture/07-deployment-view.md`, section [7.2](../architecture/07-deployment-view.md#72-aws-environment) (CloudWatch Logs); `docs/architecture/08-cross-cutting-concepts.md`, section [8.3](../architecture/08-cross-cutting-concepts.md#83-logging-and-monitoring)

### API-FE-003.1-S1: Operator filters the log group by request identifier

**GIVEN**
* The deployed Lambda log group contains the record for the rejected mission with request identifier `req-123`

**WHEN**
* The operator filters the log group for `req-123`

**THEN**
* Exactly one matching line is shown: `mission rejected request_id=req-123 reason=unknown command 'X' at index 2`
* No matching line contains the full command string `FFX` or a credential

## API-FE-003.2: Show warm response timing to the HTTP client

**Architecture:** `docs/architecture/10-quality-requirements.md`, section [10.2](../architecture/10-quality-requirements.md#102-quality-scenarios) (Q7); `docs/architecture/03-system-scope-and-context.md`, section [3.2](../architecture/03-system-scope-and-context.md#32-technical-context) (Result output)

### API-FE-003.2-S1: Client receives the 100-command result within 500 ms

**GIVEN**
* The deployed API is warm and the client has a mission body with a `100x100` map, start `(0,0)` heading `N` and 99 `F` commands followed by `R`

**WHEN**
* The operator submits the mission with an HTTP client to `POST` the API endpoint

**THEN**
* The client receives HTTP status `200`
* The client receives response body exactly `{"x": 0, "y": 99, "heading": "E"}`
* The client observes the response within 500 ms, excluding a possible cold start

---

## Implementation Order

1. API-INFRA-003.1, API-INFRA-003.2, API-INFRA-003.3, API-INFRA-003.4
2. API-BE-003.1, API-BE-003.2, API-BE-003.3
3. API-FE-003.1, API-FE-003.2
4. API-STORY-003 end to end (S1, S2)
