"""Run the API with `python -m rag_service`."""

from __future__ import annotations

import uvicorn

from rag_service.config import get_settings


def main() -> None:
    settings = get_settings()
    uvicorn.run(
        "rag_service.api:app",
        host=settings.host,
        port=settings.port,
        reload=False,
    )


if __name__ == "__main__":
    main()
