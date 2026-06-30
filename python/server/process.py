from __future__ import annotations

import os
import signal
import subprocess
from dataclasses import dataclass
from typing import Optional

from core.logger import logger


@dataclass
class ServerProcess:
    process: subprocess.Popen

    def pid(self) -> int:
        return self.process.pid

    def is_running(self) -> bool:
        return self.process.poll() is None

    def terminate(self):
        """Graceful stop"""
        if self.is_running():
            logger.info(f"[Server] Terminating PID={self.pid()}")
            self.process.terminate()

    def kill(self):
        """Force kill"""
        if self.is_running():
            logger.warning(f"[Server] Killing PID={self.pid()}")

            if os.name == "nt":
                subprocess.run(
                    ["taskkill", "/F", "/PID", str(self.pid())],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            else:
                self.process.kill()

    def wait(self, timeout: Optional[int] = None):
        try:
            self.process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            logger.warning("[Server] Timeout → killing process")
            self.kill()