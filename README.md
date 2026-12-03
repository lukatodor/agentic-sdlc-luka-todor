# Mars Rover Kata — Agentic SDLC

[![CI](https://github.com/lukatodor/agentic-sdlc-luka-todor/actions/workflows/ci.yml/badge.svg)](https://github.com/lukatodor/agentic-sdlc-luka-todor/actions/workflows/ci.yml)
[![Docs](https://github.com/lukatodor/agentic-sdlc-luka-todor/actions/workflows/docs-deploy.yml/badge.svg)](https://lukatodor.github.io/agentic-sdlc-luka-todor/)

A Mars Rover simulator built end to end with an AI-assisted software development
lifecycle: architecture (arc42 + C4), user stories, CI/CD and strict TDD, each step
driven by a dedicated agent.

📖 **Documentation:** https://lukatodor.github.io/agentic-sdlc-luka-todor/

## The Problem

A rover lands on a rectangular map with obstacles. It receives a start cell, a heading
(`N`, `E`, `S`, `W`) and a command string:

| Command | Effect |
|---------|--------|
| `F` | move one cell forward |
| `L` | turn left 90° |
| `R` | turn right 90° |

A forward move onto an obstacle or outside the map is skipped and the rover stays in
place; the remaining commands still run (ADR-002). The result is the final cell and
heading. Invalid missions are rejected with an `INVALID_MISSION` error.

**Mission:**

```json
{
  "map": {"width": 5, "height": 4, "obstacles": [[2, 2], [3, 1]]},
  "start": {"x": 1, "y": 1, "heading": "N"},
  "commands": "FFLFR"
}
```

**Result:**

```json
{"x": 0, "y": 3, "heading": "N"}
```

## Tech Stack and Architecture

- **Python 3.12**, pure navigation engine with no I/O
- **CLI adapter** reads a mission JSON file and prints the result, optionally with an ASCII map (ADR-005)
- **Lambda adapter** maps an API Gateway proxy event to the engine (`200`, `400`, `500`)
- **Docker** as the build and test environment (ADR-004)
- **pytest**, pre-commit hooks (black, isort, ruff, bandit, detect-secrets, PlantUML, Docker tests)
- **GitHub Actions** for CI and for the documentation site
- **Sphinx** documentation published to GitHub Pages
The engine follows ports and adapters: Rover State, Grid Rules, Command Executor and the
Mission Model contain all domain logic, and the CLI and Lambda adapters are thin layers
around it. See the [architecture documentation](docs/architecture/) (arc42, C4 diagrams,
ADRs).

## Build and Run

```bash
docker build -t kata-tests .
docker run --rm kata-tests
```

The container runs the full test suite and, if it passes, runs the example mission from
`examples/mission.json` and prints the result.

Run your own mission:

```bash
docker run --rm -v "$(pwd)/my-mission.json":/data/mission.json \
  kata-tests python -m mars_rover.cli /data/mission.json
```

## Map View and Examples

Add `--show` to print an ASCII map before the JSON result:

```bash
docker run --rm kata-tests python -m mars_rover.cli examples/maze.json --show
```

```
. . . . .
. . # . .
. . . # .
S * * ^ .

{"x": 3, "y": 0, "heading": "N"}
```

Legend: `.` empty, `#` obstacle, `S` start, `*` visited, `^ > v <` final position and
heading. Without `--show` the output is only the JSON line, exactly as before.

| Example | Result |
|---------|--------|
| `mission.json` | `{"x": 0, "y": 3, "heading": "N"}` |
| `maze.json` | `{"x": 3, "y": 0, "heading": "N"}` |
| `blocked.json` | `{"x": 2, "y": 1, "heading": "E"}` (obstacle blocks the move) |
| `boundary.json` | `{"x": 4, "y": 3, "heading": "E"}` (map edge blocks the move) |
| `corner.json` | `{"x": 4, "y": 0, "heading": "E"}` |
| `square.json` | `{"x": 1, "y": 1, "heading": "N"}` (closed loop) |
| `invalid-heading.json` | `INVALID_MISSION: unknown heading 'Q'` |
| `missing-field.json` | `INVALID_MISSION: missing field 'commands'` |
| `malformed.json` | `INVALID_MISSION: malformed JSON in mission file` |
| `start-on-obstacle.json` | `INVALID_MISSION: start cell (1, 1) is on an obstacle` |

Run them all:

```bash
for f in examples/*.json; do echo "== $f"; docker run --rm kata-tests python -m mars_rover.cli "$f" --show; done
```

## Tests

```bash
# all tests in Docker, as in CI
docker run --rm kata-tests pytest tests/ -v

# against your working copy without rebuilding the image
docker run --rm -u "$(id -u):$(id -g)" -v "$(pwd)":/app -w /app kata-tests pytest tests/ -v
```

Every test maps to a scenario ID from the user stories (e.g.
`test_nav_be_001_1_s1_...` → `NAV-BE-001.1-S1`) and every commit references its issue
and scenario, so the RED → GREEN → REFACTOR history is visible in `git log` and CI.

## Project Structure

```
.
├── src/mars_rover/          # engine and adapters
├── tests/                   # pytest suite, one file per building block
├── examples/                # successful and failing demo missions
├── docs/
│   ├── architecture/        # arc42 chapters, C4 and sequence diagrams
│   ├── user-stories/        # story inventory and bundles
│   ├── conf.py, index.rst   # Sphinx site
├── .github/workflows/       # ci.yml, docs-deploy.yml
├── .kiro/agents/            # agents for Kiro CLI
├── .opencode/agents/        # agents for OpenCode
├── scripts/hooks/           # pre-commit hook scripts
├── Dockerfile
└── pyproject.toml
```

## Agents

| Agent | Purpose |
|-------|---------|
| git-agent | issues, branches, commits and pull requests following team conventions |
| architecture-agent | arc42 chapters with PlantUML C4 diagrams |
| requirements-agent | user stories with Pareto prioritization and GIVEN-WHEN-THEN scenarios |
| cicd-agent | Dockerfile and GitHub Actions pipeline |
| tdd-bdd-agent | implementation one test at a time with RED-GREEN-REFACTOR |

## Course Progress

- [x] Module 1: Git — workflow agent
- [x] Module 2: Software Architecture — arc42 design agent
- [x] Module 3: Software Requirements — user story derivation agent
- [x] Module 4: CI/CD — deployment pipeline agent
- [x] Module 5: TDD/BDD — multi-agent test system
- [x] Module 6: Final Project — individual kata using all agents
## Author

**Luka Todor** — [@lukatodor](https://github.com/lukatodor)
Agentic SDLC: Building a Software Factory

## License

[MIT](LICENSE)
