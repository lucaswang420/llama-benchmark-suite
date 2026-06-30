from __future__ import annotations

from dataclasses import dataclass
from typing import List

from core.types import BenchmarkResult


# ----------------------------
# 输出结构
# ----------------------------
@dataclass
class MetricResult:
    ngl: int
    threads: int
    context: int

    tps: float
    ttft: float

    score: float

    efficiency: float
    stability: float

    is_pareto: bool

    penalty: float = 0.0


# ----------------------------
# 核心计算器
# ----------------------------
class MetricsCalculator:

    def __init__(self):

        # 权重（后续可 config 化）
        self.w_tps = 0.6
        self.w_ttft = 0.3
        self.w_stability = 0.1

    # ----------------------------
    # 主入口
    # ----------------------------
    def compute(self, r: BenchmarkResult) -> MetricResult:

        # ----------------------------
        # 1. 基础归一化
        # ----------------------------
        tps_norm = self._normalize_tps(r.tps)
        ttft_norm = self._normalize_ttft(r.ttft)

        # ----------------------------
        # 2. efficiency（效率）
        # TPS / VRAM / context 未来可扩展
        # ----------------------------
        efficiency = r.tps / (r.context / 4096)

        # ----------------------------
        # 3. stability（稳定性）
        # 简化版本：token 越多越稳定
        # ----------------------------
        stability = min(r.tokens / 256, 1.0)

        # ----------------------------
        # 4. penalty（惩罚项）
        # ----------------------------
        penalty = self._compute_penalty(r)

        # ----------------------------
        # 5. score（核心评分）
        # ----------------------------
        score = (
            tps_norm * self.w_tps +
            ttft_norm * self.w_ttft +
            stability * self.w_stability
        ) - penalty

        return MetricResult(
            ngl=r.ngl,
            threads=r.threads,
            context=r.context,
            tps=r.tps,
            ttft=r.ttft,
            score=score,
            efficiency=efficiency,
            stability=stability,
            is_pareto=False,  # 后面 analyzer 填
            penalty=penalty
        )

    # ----------------------------
    # TPS 归一化（关键）
    # ----------------------------
    def _normalize_tps(self, tps: float) -> float:

        # 假设 0~20 tok/s
        return min(tps / 20.0, 1.0)

    # ----------------------------
    # TTFT 归一化（越低越好）
    # ----------------------------
    def _normalize_ttft(self, ttft: float) -> float:

        # 0~2s
        return max(0.0, 1.0 - (ttft / 2.0))

    # ----------------------------
    # penalty system（关键扩展点）
    # ----------------------------
    def _compute_penalty(self, r: BenchmarkResult) -> float:

        penalty = 0.0

        # TTFT过高
        if r.ttft > 1.5:
            penalty += 0.3

        # TPS过低
        if r.tps < 5:
            penalty += 0.4

        # OOM风险（经验规则）
        if r.context >= 16384 and r.ngl < 28:
            penalty += 0.2

        return penalty


# ----------------------------
# Pareto Front
# ----------------------------
def pareto_front(results: List[MetricResult]) -> List[MetricResult]:

    pareto = []

    for i, r1 in enumerate(results):

        dominated = False

        for j, r2 in enumerate(results):

            if i == j:
                continue

            # r2 dominates r1
            if (
                r2.score >= r1.score and
                r2.tps >= r1.tps and
                r2.ttft <= r1.ttft and
                (r2.score > r1.score or r2.tps > r1.tps or r2.ttft < r1.ttft)
            ):
                dominated = True
                break

        if not dominated:
            r1.is_pareto = True
            pareto.append(r1)

    return pareto