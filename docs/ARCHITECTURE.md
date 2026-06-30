# Architecture

## Overview

`llama-benchmark-suite` is designed as a modular benchmarking framework for **llama.cpp**.

The framework separates orchestration, benchmarking, analysis and reporting into independent modules to simplify maintenance and future expansion.

```
          config.json
               │
               ▼
        Task Scheduler
               │
               ▼
      Start llama-server
               │
               ▼
      Health Check Ready
               │
               ▼
      Streaming Benchmark
               │
               ▼
      Metrics Collection
               │
               ▼
      Resource Monitor
               │
               ▼
      Result Storage
               │
               ▼
      Analyzer
               │
               ▼
      HTML / CSV / JSON Report
```

---

# Layer Design

The project consists of six layers.

## Configuration Layer

Responsible for:

- configuration loading
- validation
- parameter generation

Modules:

```
core/config.py
```

---

## Orchestration Layer

Responsible for:

- parameter scheduling
- server lifecycle
- benchmark execution

Modules:

```
scripts/
```

---

## Benchmark Layer

Responsible for:

- OpenAI API communication
- Streaming
- TTFT measurement
- TPS measurement

Modules:

```
benchmark/
```

---

## Monitor Layer

Responsible for:

- GPU utilization
- GPU memory
- CPU utilization
- RAM usage

Modules:

```
monitor/
```

---

## Analysis Layer

Responsible for:

- ranking
- Pareto front
- score calculation
- recommendation

Modules:

```
report/analyzer.py
```

---

## Report Layer

Responsible for:

- HTML report
- CSV export
- Markdown export

Modules:

```
report/
```

---

# Data Flow

```
config.json
      │
      ▼
Parameter Generator
      │
      ▼
Start Server
      │
      ▼
Wait Ready
      │
      ▼
Benchmark
      │
      ▼
Metrics
      │
      ▼
JSON
      │
      ▼
Analyzer
      │
      ▼
HTML
```

---

# Design Principles

The framework follows several principles.

## Single Responsibility

Every module has one responsibility.

For example:

```
benchmark/

stream.py

Only responsible for streaming inference.
```

---

## Stateless Benchmark

Each benchmark task should be independent.

The framework starts a fresh server for every configuration.

This guarantees reproducibility.

---

## Configuration Driven

No benchmark logic should be hard-coded.

Everything should come from

```
config.json
```

---

## Platform Independence

The benchmarking logic is implemented in Python.

PowerShell and Bash are only orchestration wrappers.

---

# Future Extensions

The architecture supports future modules.

Examples:

```
optimizer/

bayesian.py

genetic.py

simulated_annealing.py
```

```
dashboard/

FastAPI

WebSocket

Realtime Monitor
```

```
distributed/

Multiple benchmark workers
```

---

# Benchmark Pipeline

```
Generate Config
        │
        ▼
Start Server
        │
        ▼
Warmup
        │
        ▼
Streaming Test
        │
        ▼
Metrics
        │
        ▼
Save JSON
        │
        ▼
Stop Server
        │
        ▼
Next Config
```

---

# Long-term Goal

The long-term goal of this project is to evolve from a benchmarking framework into an automatic inference optimization platform capable of finding the optimal llama.cpp configuration with minimal human intervention.