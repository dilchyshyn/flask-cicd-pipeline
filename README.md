# Flask CI/CD pipeline

[![CI/CD](https://github.com/dilchyshyn/flask-cicd-pipeline/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/dilchyshyn/flask-cicd-pipeline/actions/workflows/ci-cd.yml)

A GitHub Actions pipeline that lints, tests, containerizes and deploys a small Flask service to AWS EC2 on every push to `main`.

The application is deliberately minimal, with a single health endpoint. The focus of this project is the pipeline around it.

## Pipeline

```mermaid
flowchart LR
    push[Push to main] --> lint[Lint<br/>Ruff]
    lint --> test[Test<br/>pytest]
    test --> build[Build<br/>Docker image]
    build --> ghcr[(GitHub Container<br/>Registry)]
    ghcr --> deploy[Deploy<br/>AWS EC2 over SSH]
    deploy --> check[Version check<br/>GET /health]
```

| Job | What it does |
|---|---|
| `lint` | Checks code quality and formatting with Ruff |
| `test` | Runs the pytest suite |
| `build` | Builds the Docker image, tags it with the commit SHA and pushes it to GitHub Container Registry |
| `deploy` | Connects to the EC2 instance over SSH, pulls the image, replaces the running container and checks the deployed version |

Each job starts only if the previous one succeeds, so code that fails linting or tests never reaches the server. Pull requests run `lint`, `test` and the image build, but do not push or deploy anything.

## How it works

- **Traceable releases:** the commit SHA is both the image tag and the `APP_VERSION` value baked into the image. After deployment the pipeline calls `/health` and fails if the returned version is not the commit it has just deployed.
- **Secrets:** the server address and SSH key are stored in GitHub Secrets. Registry access uses the short-lived `GITHUB_TOKEN`.
- **Container:** the service runs under Gunicorn as a non-root user.
- **Rollback:** re-running the pipeline for an earlier commit deploys that version again.

## Tech stack

Python, Flask, Gunicorn, Ruff, pytest, Docker, GitHub Actions, GitHub Container Registry, AWS EC2 (Ubuntu)

## Endpoint

`GET /health`

```json
{"status": "ok", "version": "<commit SHA>"}
```

Outside the pipeline, `version` defaults to `dev`.

## Run locally

With Docker:

```bash
docker build -t flask-cicd-pipeline .
docker run --rm -p 8000:8000 flask-cicd-pipeline
curl -f http://localhost:8000/health
```

With Python 3.11 or later:

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"

ruff check .
ruff format --check .
pytest
gunicorn --bind 0.0.0.0:8000 app.main:app
```

## Deployment setup

The `deploy` job needs an Ubuntu server with Docker installed, where the `ubuntu` user can run Docker commands and port 80 is open, plus two repository secrets:

| Secret | Value |
|---|---|
| `EC2_HOST` | Public IP address or hostname of the server |
| `EC2_SSH_KEY` | Private SSH key for the `ubuntu` user |
