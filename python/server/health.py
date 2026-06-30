from __future__ import annotations

import time
import httpx

from core.logger import logger


class ServerHealthChecker:

    def __init__(self, host: str, port: int):
        self.url = f"http://{host}:{port}/v1/models"

    def wait_ready(self, timeout: int = 120):

        logger.info("[Health] Waiting for server ready...")

        start = time.time()

        while time.time() - start < timeout:

            try:
                r = httpx.get(self.url, timeout=2)

                if r.status_code == 200:
                    logger.info("[Health] Server READY")
                    return True

            except Exception:
                pass

            time.sleep(1)

        raise TimeoutError("Server not ready within timeout")