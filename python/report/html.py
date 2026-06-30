from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List

from core.logger import logger


class HTMLReportBuilder:

    def __init__(self, output_dir: str = "reports"):

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # -----------------------------
    # 主入口
    # -----------------------------
    def build(self, report: Dict[str, Any], results: List[Dict[str, Any]]):

        logger.info("[HTML] Building report.html...")

        best = report["best_config"]
        top_k = report["top_k"]

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>llama-benchmark-suite Report</title>

    <script src="https://cdn.plot.ly/plotly-2.30.0.min.js"></script>

    <style>
        body {{
            font-family: Arial;
            margin: 20px;
        }}

        .card {{
            padding: 16px;
            border: 1px solid #ddd;
            margin-bottom: 20px;
            border-radius: 8px;
        }}

        table {{
            border-collapse: collapse;
            width: 100%;
        }}

        th, td {{
            border: 1px solid #ddd;
            padding: 8px;
            text-align: center;
        }}

        th {{
            background: #f4f4f4;
        }}
    </style>
</head>

<body>

<h1>🚀 llama-benchmark-suite Report</h1>

<div class="card">
    <h2>🏆 Best Config</h2>
    <pre>{json.dumps(best, indent=2)}</pre>
</div>

<div class="card">
    <h2>📊 Top K Configs</h2>
    {self._render_table(top_k)}
</div>

<div class="card">
    <h2>📈 TPS vs TTFT</h2>
    <div id="chart"></div>
</div>

<script>
    const data = {json.dumps(results)};

    const tps = data.map(x => x.tps);
    const ttft = data.map(x => x.ttft);
    const labels = data.map(x => `ngl=${{x.ngl}} thr=${{x.threads}} ctx=${{x.context}}`);

    const trace = {{
        x: ttft,
        y: tps,
        mode: 'markers',
        type: 'scatter',
        text: labels,
        marker: {{
            size: 10
        }}
    }};

    Plotly.newPlot('chart', [trace], {{
        title: 'Pareto Distribution (TTFT vs TPS)',
        xaxis: {{ title: 'TTFT (s)' }},
        yaxis: {{ title: 'TPS' }}
    }});
</script>

</body>
</html>
"""

        path = self.output_dir / "report.html"

        path.write_text(html, encoding="utf-8")

        logger.info(f"[HTML] Saved → {path}")

    # -----------------------------
    # table render
    # -----------------------------
    def _render_table(self, top_k: List[Dict[str, Any]]) -> str:

        rows = ""

        for r in top_k:

            rows += f"""
            <tr>
                <td>{r['ngl']}</td>
                <td>{r['threads']}</td>
                <td>{r['context']}</td>
                <td>{r['tps']:.2f}</td>
                <td>{r['ttft']:.3f}</td>
                <td>{r['score']:.3f}</td>
            </tr>
            """

        return f"""
        <table>
            <tr>
                <th>NGL</th>
                <th>Threads</th>
                <th>Context</th>
                <th>TPS</th>
                <th>TTFT</th>
                <th>Score</th>
            </tr>
            {rows}
        </table>
        """