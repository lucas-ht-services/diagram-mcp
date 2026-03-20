# Contributing

Thanks for your interest in contributing to diagram-mcp!

## Getting started

1. Fork the repository and clone it locally
2. Install prerequisites: [Docker](https://docs.docker.com/get-docker/), [Task](https://taskfile.dev), and [uv](https://docs.astral.sh/uv/)
3. Start the dev environment:

```bash
# Start using docker compose with hot reload
task dev
```

## Development workflow

```bash
# Run tests
task test

# Lint and format
task lint
task format
```

## Making changes

1. Create a branch from `main`
2. Make your changes
3. Ensure `task lint` and `task test` pass
4. Open a pull request against `main`

## Pull requests

- Keep PRs focused on a single change
- Write a clear title and description
- Link related issues if applicable
- Ensure CI passes before requesting review

## Reporting bugs

Open an [issue](https://github.com/lucas-ht-services/diagram-mcp/issues/new?template=bug_report.yaml) with steps to reproduce.

## Suggesting features

Open an [issue](https://github.com/lucas-ht-services/diagram-mcp/issues/new?template=feature_request.yaml) describing the use case and expected behavior.
