from __future__ import annotations

import time
from typing import Dict, Any, Optional

import httpx

from core.logger import logger
from core.timer import Timer
from core.types import BenchmarkResult


class StreamingBenchmark:

    def __init__(self, host: str, port: int):

        self.base_url = f"http://{host}:{port}/v1/chat/completions"

    # -------------------------
    # 主入口
    # -------------------------
    def run(self, config: Dict[str, Any], prompt: str) -> BenchmarkResult:

        payload = {
            "model": "local-model",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0,
            "stream": True,
            "max_tokens": config.get("max_tokens", 256)
        }

        ttft = None
        first_token_time = None

        token_count = 0
        start_time = time.perf_counter()

        text_buffer = ""

        try:

            with httpx.stream(
                "POST",
                self.base_url,
                json=payload,
                timeout=None,
            ) as response:

                if response.status_code != 200:
                    raise RuntimeError(f"HTTP {response.status_code}")

                for line in response.iter_lines():

                    if not line:
                        continue

                    # Handle both str and bytes (httpx compatibility)
                    if isinstance(line, bytes):
                        line = line.decode("utf-8")

                    # SSE format
                    if "data:" not in line:
                        continue

                    data = line.replace("data:", "").strip()

                    if data == "[DONE]":
                        break

                    # 解析 token chunk
                    try:
                        import json
                        chunk = json.loads(data)

                        delta = chunk["choices"][0]["delta"].get("content", "")

                        if delta:

                            token_count += 1
                            text_buffer += delta

                            now = time.perf_counter()

                            # TTFT
                            if first_token_time is None:
                                first_token_time = now
                                ttft = first_token_time - start_time

                    except Exception as e:
                        logger.warning(f"Parse error: {e}")

        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            raise

        end_time = time.perf_counter()

        total_time = end_time - start_time

        generation_time = total_time - (ttft or 0)

        # -------------------------
        # TPS 计算（真实）
        # -------------------------
        tps = token_count / generation_time if generation_time > 0 else 0

        # -------------------------
        # Score（简单线性模型）
        # -------------------------
        score = self._score(tps, ttft or 999)

        result = BenchmarkResult(
            ngl=config["ngl"],
            threads=config["threads"],
            context=config["context"],
            batch=config.get("batch", 512),
            ubatch=config.get("ubatch", 512),

            ttft=ttft or 0,
            generation_time=generation_time,
            total_time=total_time,
            tokens=token_count,
            tps=tps,
            score=score,
        )

        logger.info(
            f"[Benchmark] "
            f"TTFT={result.ttft:.3f}s "
            f"TPS={result.tps:.2f} "
            f"Tokens={result.tokens} "
            f"Score={result.score:.2f}"
        )

        return result

    # -------------------------
    # scoring function
    # -------------------------
    def _score(self, tps: float, ttft: float) -> float:

        # 可以后续升级成 Pareto / ML model
        return (tps * 0.7) + (1 / (ttft + 0.1)) * 0.3