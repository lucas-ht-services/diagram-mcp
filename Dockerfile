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

FROM gcr.io/distroless/cc:nonroot

ENV PATH="/.venv/bin:$PATH"         \
    PYTHONUNBUFFERED=1              \
    PYTHONDONTWRITEBYTECODE=1       \
    PYTHONHASHSEED=random           \
    PYTHONFAULTHANDLER=1

COPY --chown=nonroot:nonroot --from=build /python /python
COPY --chown=nonroot:nonroot --from=build /.venv /.venv
COPY --chown=nonroot:nonroot . /app
COPY --chown=nonroot:nonroot --from=build /data/database /app/database

USER nonroot

WORKDIR /app
CMD ["python", "main.py"]
