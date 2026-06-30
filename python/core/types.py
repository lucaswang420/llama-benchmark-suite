from dataclasses import dataclass, asdict
from typing import Optional
from pathlib import Path


@dataclass(slots=True)
class BenchmarkConfig:
    model: Path
    server: Path
    host: str
    port: int

    prompt: str
    temperature: float
    top_p: float
    max_tokens: int
    stream: bool


@dataclass(slots=True)
class ServerArgs:
    ngl: int
    threads: int
    context: int
    batch: int
    ubatch: int

    flash_attn: bool
    cache_type_k: str
    cache_type_v: str


@dataclass(slots=True)
class BenchmarkResult:

    ngl: int
    threads: int
    context: int
    batch: int
    ubatch: int

    ttft: float
    generation_time: float
    total_time: float

    tokens: int

    tps: float

    gpu_memory: Optional[float] = None
    cpu_memory: Optional[float] = None

    score: float = 0

    error: Optional[str] = None

    def to_dict(self):
        return asdict(self)