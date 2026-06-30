from __future__ import annotations

from typing import List, Dict, Any

from core.config import ConfigLoader
from core.logger import logger

from server.launcher import LlamaServerLauncher
from server.health import ServerHealthChecker

from benchmark.stream import StreamingBenchmark
from benchmark.metrics import MetricsCalculator, pareto_front

from report.analyzer import BenchmarkAnalyzer
from report.html import HTMLReportBuilder


# -----------------------------
# grid generator
# -----------------------------
from itertools import product


def generate_grid(grid: Dict[str, List[Any]]):
    keys = list(grid.keys())

    for values in product(*grid.values()):
        yield dict(zip(keys, values))


# -----------------------------
# main pipeline
# -----------------------------
def main():

    logger.info("=============== V4.0 BENCHMARK START ===============")

    # -----------------------------
    # 1. load config
    # -----------------------------
    loader = ConfigLoader("config/config.json")
    raw_config, cfg = loader.load()

    grid = raw_config["grid"]

    host = raw_config["llama"]["host"]
    port = raw_config["llama"]["port"]

    server_launcher = LlamaServerLauncher(raw_config)
    health_checker = ServerHealthChecker(host, port)

    benchmark = StreamingBenchmark(host, port)
    metrics = MetricsCalculator()

    results = []
    metric_results = []

    # -----------------------------
    # 2. iterate grid
    # -----------------------------
    for i, params in enumerate(generate_grid(grid)):

        logger.info(f"\n[TEST {i}] params={params}")

        # -------------------------
        # start server
        # -------------------------
        server = server_launcher.start(params)

        try:
            # -------------------------
            # wait ready
            # -------------------------
            health_checker.wait_ready()

            # -------------------------
            # run benchmark
            # -------------------------
            result = benchmark.run(
                config=params,
                prompt=raw_config["benchmark"]["prompt"]
            )

            # -------------------------
            # compute metrics
            # -------------------------
            metric = metrics.compute(result)

            metric_results.append(metric)
            results.append(metric.__dict__)

        except Exception as e:
            logger.error(f"[Pipeline Error] {e}")

        finally:
            server.terminate()

    # -----------------------------
    # 3. compute pareto
    # -----------------------------
    pareto = pareto_front(metric_results)

    pareto_set = set(id(r) for r in pareto)

    for r in metric_results:
        r.is_pareto = id(r) in pareto_set

    # -----------------------------
    # 4. analyze
    # -----------------------------
    analyzer = BenchmarkAnalyzer()
    report = analyzer.analyze(metric_results)

    # -----------------------------
    # 5. html report
    # -----------------------------
    html = HTMLReportBuilder()
    html.build(report, results)

    logger.info("=============== BENCHMARK COMPLETE ===============")

    logger.info(f"BEST CONFIG: {report['best_config']}")


# -----------------------------
# entry
# -----------------------------
if __name__ == "__main__":
    main()