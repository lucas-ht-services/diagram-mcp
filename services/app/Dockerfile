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
    build-essential                                                 \
    curl                                                            \
                                                                    \
    # Chromium deps required by D2/Playwright for PNG/GIF rendering \
    libglib2.0-0                                                    \
    libnss3                                                         \
    libnspr4                                                        \
    libdbus-1-3                                                     \
    libatk1.0-0                                                     \
    libatk-bridge2.0-0                                              \
    libcups2                                                        \
    libdrm2                                                         \
    libexpat1                                                       \
    libxcb1                                                         \
    libxkbcommon0                                                   \
    libatspi2.0-0                                                   \
    libx11-6                                                        \
    libxcomposite1                                                  \
    libxdamage1                                                     \
    libxext6                                                        \
    libxfixes3                                                      \
    libxrandr2                                                      \
    libgbm1                                                         \
    libpango-1.0-0                                                  \
    libcairo2                                                       \
    libasound2                                                      \
                                                                    \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://d2lang.com/install.sh | sh -s -- --prefix=/usr/local

RUN useradd --create-home --uid 65532 --user-group nonroot

ENV PATH="/.venv/bin:$PATH"         \
    PYTHONUNBUFFERED=1              \
    PYTHONDONTWRITEBYTECODE=1       \
    PYTHONHASHSEED=random           \
    PYTHONFAULTHANDLER=1            \
                                    \
    WEB_CONCURRENCY=4               \
    FORWARDED_ALLOW_IPS="*"

COPY --chown=nonroot:nonroot --from=build /python /python
COPY --chown=nonroot:nonroot --from=build /.venv /.venv
COPY --chown=nonroot:nonroot app/ /app/app/
COPY --chown=nonroot:nonroot main.py /app/

USER nonroot

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health/').read()"]

WORKDIR /app
CMD ["python", "main.py"]


LABEL org.opencontainers.image.title="diagram-mcp"                                          \
    org.opencontainers.image.source="https://github.com/lucas-ht-services/diagram-mcp"      \
    org.opencontainers.image.description="Diagram MCP"                                      \
                                                                                            \
    org.opencontainers.image.vendor="lucas-ht-services"                                     \
    org.opencontainers.image.authors="lucas-ht"
