from __future__ import annotations

import logging
from collections.abc import Callable, Iterable
from typing import TYPE_CHECKING, Any, TypeVar

from fastapi import status
from fastapi.routing import APIRoute
from starlette.routing import BaseRoute, Mount


if TYPE_CHECKING:
    from fastapi import FastAPI


F = TypeVar("F", bound=Callable[..., Any])

_MUTE_ATTR = "__mute_uvicorn_access_log__"


def suppress_access_log[F: Callable[..., Any]](func: F) -> F:
    """
    Marks an endpoint so its Uvicorn access log line is suppressed.

    Example:
    ```
    @app.get("/health")
    @suppress_access_log
    async def health_check(): ...
    ```
    """
    setattr(func, _MUTE_ATTR, True)
    return func


class _UvicornAccessRouteFilter(logging.Filter):
    def __init__(self, muted_path_regexes: list[Any]) -> None:
        super().__init__()
        self._muted = muted_path_regexes

    def filter(self, record: logging.LogRecord) -> bool:
        # Allow WARNING+ level logs
        if record.levelno >= logging.WARNING:
            return True
        try:
            status_code = record.args[4]
            if isinstance(status_code, int) and status_code >= status.HTTP_400_BAD_REQUEST:
                return True
        except Exception:
            pass

        try:
            path = record.args[2]
            if not isinstance(path, str):
                return True
        except Exception:
            return True

        path_no_qs = path.split("?", 1)[0]

        for rx in self._muted:
            try:
                if rx.match(path_no_qs):
                    return False
            except Exception:
                return True

        return True


def _iter_routes(routes: Iterable[BaseRoute]) -> Iterable[BaseRoute]:
    for r in routes:
        yield r

        if not isinstance(r, Mount):
            continue

        sub_routes = getattr(r.app, "routes", None)
        if sub_routes:
            yield from _iter_routes(sub_routes)


def install_access_log_filter(app: FastAPI) -> None:
    """
    Collects muted routes and installs a filter on `uvicorn.access`.

    Call this after all routers are included (or in a startup event).
    """
    muted_regexes: list[Any] = []

    for route in _iter_routes(app.routes):
        if isinstance(route, APIRoute):
            endpoint = route.endpoint
            if getattr(endpoint, _MUTE_ATTR, False):
                muted_regexes.append(route.path_regex)

    if not muted_regexes:
        return

    access_logger = logging.getLogger("uvicorn.access")
    access_logger.addFilter(_UvicornAccessRouteFilter(muted_regexes))
