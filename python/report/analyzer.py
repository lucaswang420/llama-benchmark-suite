from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import List, Dict, Any

from core.logger import logger
from benchmark.metrics import MetricResult


class BenchmarkAnalyzer:

    def __init__(self, output_dir: str = "reports"):

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # -----------------------------
    # 主入口
    # -----------------------------
    def analyze(self, results: List[MetricResult]) -> Dict[str, Any]:

        logger.info("[Analyzer] Start analyzing results...")

        if not results:
            raise ValueError("Empty results")

        # -----------------------------
        # 1. 找 Pareto Front
        # -----------------------------
        pareto = [r for r in results if r.is_pareto]

        # 如果没有 Pareto（兜底）
        if not pareto:
            pareto = results

        # -----------------------------
        # 2. Best Config（核心逻辑）
        # -----------------------------
        best = self._select_best(pareto)

        # -----------------------------
        # 3. Top-K
        # -----------------------------
        top_k = sorted(
            results,
            key=lambda x: x.score,
            reverse=True
        )[:10]

        # -----------------------------
        # 4. 输出结构
        # -----------------------------
        report = {
            "best_config": self._serialize(best),
            "top_k": [self._serialize(r) for r in top_k],
            "pareto_size": len(pareto),
            "total_tests": len(results)
        }

        # -----------------------------
        # 5. 保存 best_config.json
        # -----------------------------
        self._save_best(best)

        # -----------------------------
        # 6. 保存完整 report.json
        # -----------------------------
        self._save_report(report)

        logger.info(
            f"[Analyzer] Best score={best.score:.4f} "
            f"TPS={best.tps:.2f} "
            f"TTFT={best.ttft:.3f}"
        )

        return report

    # -----------------------------
    # best selection logic
    # -----------------------------
    def _select_best(self, candidates: List[MetricResult]) -> MetricResult:

        # 1. 优先 Pareto
        # 2. score 最高
        # 3. TPS 次优
        # 4. TTFT 最低

        best = sorted(
            candidates,
            key=lambda r: (
                r.score,
                r.tps,
                -r.ttft
            ),
            reverse=True
        )[0]

        return best

    # -----------------------------
    # serialization
    # -----------------------------
    def _serialize(self, r: MetricResult) -> Dict[str, Any]:

        return asdict(r)

    # -----------------------------
    # save best config
    # -----------------------------
    def _save_best(self, best: MetricResult):

        path = self.output_dir / "best_config.json"

        data = {
            "ngl": best.ngl,
            "threads": best.threads,
            "context": best.context,
            "score": best.score,
            "tps": best.tps,
            "ttft": best.ttft
        }

        path.write_text(
            json.dumps(data, indent=2),
            encoding="utf-8"
        )

    # -----------------------------
    # save full report
    # -----------------------------
    def _save_report(self, report: Dict[str, Any]):

        path = self.output_dir / "report.json"

        path.write_text(
            json.dumps(report, indent=2),
            encoding="utf-8"
        )