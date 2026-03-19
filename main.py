import uvicorn

from app.core.logging import setup_logging


def main() -> None:
    setup_logging()

    uvicorn.run(
        "app.app:fastapi_app",
        host="0.0.0.0",
        port=8000,
        workers=4,
        log_config=None,
    )


if __name__ == "__main__":
    main()
