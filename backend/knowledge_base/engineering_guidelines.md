# Engineering Guidelines

## Development Standards

All engineering teams at Atlas follow these guidelines to ensure code quality and consistency.

## Tech Stack

- **Backend:** Python (FastAPI), Go (microservices)
- **Frontend:** React, Next.js, TypeScript
- **Database:** PostgreSQL, Redis, ChromaDB
- **Infrastructure:** Docker, Kubernetes, GitHub Actions

## Code Review Process

1. Create feature branch from `develop`.
2. Write code with unit tests (minimum **80%** coverage).
3. Open Pull Request with description and test plan.
4. Require **2 approvals** before merge.
5. Squash merge to `develop`.

## Git Conventions

- Branch naming: `feature/`, `fix/`, `chore/`, `docs/`
- Commit messages: conventional commits format.
- Example: `feat(auth): add JWT token refresh`

## API Design

- RESTful endpoints with consistent naming.
- Version prefix: `/api/v1/`
- Always return JSON with standard error format.
- OpenAPI documentation auto-generated via FastAPI.

## Testing Requirements

| Type | Tool | Coverage |
|---|---|---|
| Unit | pytest, jest | 80% minimum |
| Integration | pytest + TestClient | Critical paths |
| E2E | Playwright | Happy paths |

## Deployment

- All services containerized with Docker.
- CI/CD via GitHub Actions.
- Staging deployment on every merge to `develop`.
- Production deployment requires manual approval.

## Security

- Never commit secrets or API keys.
- Use environment variables for configuration.
- Dependency scanning via Dependabot.
- SAST scanning in CI pipeline.

## On-Call Rotation

- Engineering teams rotate on-call duty weekly.
- P1 incidents: respond within **15 minutes**.
- P2 incidents: respond within **1 hour**.
- Post-incident review required within **48 hours**.
