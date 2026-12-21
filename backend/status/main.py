"""Entry point: `uvicorn status.main:app --host 127.0.0.1 --port 8790`."""

import logging

from status.api import create_app

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = create_app()
