import json
from pathlib import Path

from core.types import BenchmarkConfig


class ConfigLoader:

    def __init__(self, path: str):

        self.path = Path(path)

    def load(self):

        with self.path.open(
            "r",
            encoding="utf-8"
        ) as f:

            raw = json.load(f)

        llama = raw["llama"]
        bench = raw["benchmark"]

        return raw, BenchmarkConfig(

            model=Path(llama["model"]),

            server=Path(llama["server"]),

            host=llama["host"],

            port=llama["port"],

            prompt=bench["prompt"],

            temperature=bench["temperature"],

            top_p=bench["top_p"],

            max_tokens=bench["max_tokens"],

            stream=bench["stream"]

        )