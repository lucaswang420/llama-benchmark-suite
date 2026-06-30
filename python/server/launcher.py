from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict, Any

from core.logger import logger
from server.process import ServerProcess


class LlamaServerLauncher:

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def build_command(self, params: Dict[str, Any]):

        llama = self.config["llama"]

        cmd = [
            str(llama["server"]),
            "-m", str(llama["model"]),
            "--host", llama["host"],
            "--port", str(llama["port"]),
        ]

        # grid params
        cmd += ["-ngl", str(params["ngl"])]
        cmd += ["-t", str(params["threads"])]
        cmd += ["-c", str(params["context"])]
        cmd += ["-b", str(params.get("batch", 512))]
        cmd += ["-ub", str(params.get("ubatch", 512))]

        # fixed args
        cmd += ["-fa", "on"]

        return cmd

    def start(self, params: Dict[str, Any]) -> ServerProcess:

        cmd = self.build_command(params)

        logger.info(f"[Server] Starting: {' '.join(cmd)}")

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        return ServerProcess(process)