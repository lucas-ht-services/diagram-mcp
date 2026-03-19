FROM ghcr.io/astral-sh/uv:0.9.7-bookworm-slim AS build

ENV UV_NO_CACHE=1                       \
    UV_LINK_MODE=copy                   \
    UV_COMPILE_BYTECODE=1               \
    UV_PYTHON_INSTALL_DIR=/python       \
    UV_PYTHON_PREFERENCE=only-managed

RUN --mount=type=bind,source=.python-version,target=.python-version \
    uv python install

RUN --mount=type=cache,target=/root/.cache/uv                       \
    --mount=type=bind,source=uv.lock,target=uv.lock                 \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml   \
    uv sync --locked --no-dev --no-editable

FROM debian:bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends    \
    ca-certificates                                                 \
    git                                                             \
    curl                                                            \
    nodejs                                                          \
    npm                                                             \
                                                                    \
    && npm install -g svgo                                          \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 65532 --user-group nonroot

ENV PATH="/.venv/bin:$PATH"         \
    PYTHONUNBUFFERED=1              \
    PYTHONDONTWRITEBYTECODE=1       \
    PYTHONHASHSEED=random           \
    PYTHONFAULTHANDLER=1

COPY --chown=nonroot:nonroot --from=build /python /python
COPY --chown=nonroot:nonroot --from=build /.venv /.venv
COPY --chown=nonroot:nonroot sync_icons/ /app/sync_icons/
RUN mkdir -p /app/assets && chown nonroot:nonroot /app/assets

USER nonroot

WORKDIR /app
ENTRYPOINT ["python", "-m", "sync_icons"]


LABEL org.opencontainers.image.title="diagram-mcp-sync-icons"                                  \
    org.opencontainers.image.source="https://github.com/lucas-ht-services/diagram-mcp"         \
    org.opencontainers.image.description="Diagram MCP - Icon Sync"                             \
                                                                                               \
    org.opencontainers.image.vendor="lucas-ht-services"                                        \
    org.opencontainers.image.authors="lucas-ht"
