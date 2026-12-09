# Machine Learning Operations (MLOps) — MUIAAp

![MLOps Pipeline](assets/Pipeline_MLOps.png)

[![CI](https://github.com/Chicloneo/icai-muiaap-operacion-de-modelos/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Chicloneo/icai-muiaap-operacion-de-modelos/actions/workflows/ci.yml)

Repository of projects for the **Machine Learning Operations** course.

---

## Repository Structure

| Folder | Contents |
| --- | --- |
| [`semana1/`](semana1/) – [`semana13/`](semana13/) | Weekly course materials: notebooks, source code, demos, and tests. |
| [`practicas-examen/`](practicas-examen/) | 10 short labs (`p01`–`p10`) to review the full workflow ahead of the exam. |
| [`assignments/`](assignments/) | PDF handouts for the weekly assignments (`semana01`–`semana09`). |
| [`tools/`](tools/) | Auxiliary scripts (PDF generation and local training). |
| [`assets/`](assets/) | Repository images and visual assets. |

---

## Weekly Schedule

| Week | Topic | Materials |
| --- | --- | --- |
| **W1** | From prototype to operations: ML lifecycle, MLflow, and Databricks Free Edition | [`semana1/`](semana1/) |
| **W2** | Reproducible projects, environments, and dependencies (`uv`, Git, `src/`) | [`semana2/`](semana2/) |
| **W3** | Preprocessing and separating training, model, and inference | [`semana3/`](semana3/) |
| **W4** | Model serialization and contract validation with Pydantic | [`semana4/`](semana4/) |
| **W5** | Initial web interfaces with Streamlit | [`semana5/`](semana5/) |
| **W6** | UX for AI: session state, caching, and error handling | [`semana6/`](semana6/) |
| **W7** | HTTP, REST, JSON, and Python API clients | [`semana7/`](semana7/) |
| **W8** | Inference APIs with FastAPI (including LLM/tool integration) | [`semana8/`](semana8/) |
| **W9** | HTTP errors, OpenAPI documentation, and testing with `TestClient` | [`semana9/`](semana9/) |
| **W10** | API security: API keys, CORS, rate limiting, and Locust | [`semana10/`](semana10/) |
| **W11** | Containers, `Dockerfile`, and images | [`semana11/`](semana11/) |
| **W12** | Orchestration with Docker Compose, networks, and environment variables *(in progress)* | [`semana12/`](semana12/) |
| **W13** | CI/CD, deployment, monitoring, and final project wrap-up *(in progress)* | [`semana13/`](semana13/) |

---

## Exam Preparation Labs

In [`practicas-examen/`](practicas-examen/), you will find additional material to review the end-to-end course workflow. It is important for exam preparation, though it is less detailed than the weekly modules because it is meant for hands-on practice.

---

## Requirements and Setup

Projects in this repository use [`uv`](https://docs.astral.sh/uv/) to manage environments and dependencies (`pyproject.toml` and `uv.lock`).

Whenever you start working on a project or lab, sync the environment against the lockfile:

```bash
uv sync --locked
```

### Useful Commands

```bash
# Run the test suite
uv run pytest

# Format code with Ruff
uv run ruff format

# Start a local FastAPI server (update app.main:app to match the project)
uv run uvicorn app.main:app --reload

# Start a Streamlit app (update app.py to match the project)
uv run streamlit run app.py
```

Each week and lab includes its own `README.md` (or `ENUNCIADO_ALUMNOS.md` in `practicas-examen/`) with specific instructions.
