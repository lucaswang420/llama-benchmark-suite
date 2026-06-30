from __future__ import annotations

import logging
from pathlib import Path

from rich.console import Console
from rich.logging import RichHandler


console = Console()


def create_logger(
    name: str = "benchmark",
    log_dir: str = "logs",
    level: int = logging.INFO,
):

    Path(log_dir).mkdir(
        parents=True,
        exist_ok=True,
    )

    logger = logging.getLogger(name)

    logger.setLevel(level)

    logger.handlers.clear()

    formatter = logging.Formatter(

        "%(asctime)s | %(levelname)-8s | %(message)s",

        "%H:%M:%S",

    )

    file_handler = logging.FileHandler(

        Path(log_dir) / "benchmark.log",

        encoding="utf-8",

    )

    file_handler.setFormatter(formatter)

    rich_handler = RichHandler(

        rich_tracebacks=True,

        show_path=False,

        markup=True,

    )

    logger.addHandler(file_handler)

    logger.addHandler(rich_handler)

    return logger


logger = create_logger()