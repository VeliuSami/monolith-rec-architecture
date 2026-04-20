# Monolith Recommendation Architecture (TikTok-Inspired)

> A practical, recruiter-ready implementation of core ideas from ByteDance's Monolith recommendation paper, built as a multi-language systems project.

## Why This Project Exists
Modern recommendation systems are not only ML models - they are distributed, latency-sensitive systems with online updates and sparse feature infrastructure.  
This repository demonstrates those engineering patterns in a reduced-scale, interview-friendly implementation.

## Highlights
- **Collisionless sparse embeddings (C++)** with benchmark against collision-prone hashed bucket baselines.
- **Realtime recommendation serving (Go)** using globalized profile vectors and low-latency candidate scoring.
- **Latency analytics (Java)** with percentile reporting (`p50/p95/p99`) for measurable performance tuning.
- **Cross-language architecture** that mirrors production-style separation of concerns.

## Recruiter Snapshot
- **Domain:** Recommendation Systems, Distributed ML Infrastructure
- **Stack:** C++20, Go 1.22, Java 17, Maven, CMake
- **Focus Areas:** Sparse embeddings, online inference, latency optimization, system benchmarking
- **Outcome:** Reproduced core Monolith concepts at reduced scale and validated performance tradeoffs through benchmarks and profiling workflows.

## Project Timeline
- **Research window:** Sep 2025 - Mar 2026
- **Focus:** Monolith paper study, reduced-scale implementation, and performance validation

## Repository Layout
```text
.
├── cpp/embedding_store/         # collisionless vs hashed embedding benchmark
├── distributed-pipeline-platform/ # Java + Python data pipeline mini-platform
├── go/realtime_gateway/         # realtime top-N candidate generation API
├── java/latency_analyzer/       # percentile-focused latency report tool
├── data/                        # sample latency traces
├── docs/architecture.md         # architecture and design rationale
└── Makefile                     # quick commands
```

## Bonus Program: Distributed Data Pipeline Platform
A separate mini-project is included in `distributed-pipeline-platform/`:
- processes 120K+ records for candidate generation + training example generation,
- runs online anomaly detection and release safeguard policies,
- adds an independent Java release auditor for defense-in-depth validation.

## Quick Start

### 1) Build and run C++ benchmark
```bash
make cpp
./cpp/embedding_store/build/embedding_benchmark
```

Optional custom workload:
```bash
./cpp/embedding_store/build/embedding_benchmark 400000 64 90000
```
Arguments: `events dim keySpace`

### 2) Run realtime gateway (Go)
```bash
make go
```

In another terminal:
```bash
curl "http://localhost:8080/healthz"
curl "http://localhost:8080/recommend?user_id=42&top_n=5"
```

### 3) Analyze latency logs (Java)
```bash
make java
```

Or provide your own log:
```bash
cd java/latency_analyzer
mvn -q compile exec:java -Dexec.mainClass=com.veliusami.LatencyAnalyzer -Dexec.args="../../data/latency_samples_ms.log"
```

## Docker Workflow
Run the realtime gateway:
```bash
docker compose up --build realtime-gateway
```

Run benchmark profile:
```bash
docker compose --profile bench up --build cpp-benchmark
```

Run latency analysis profile:
```bash
docker compose --profile analysis up --build java-latency-analyzer
```

## CI/CD
GitHub Actions workflow at `.github/workflows/ci.yml` runs three independent jobs on every push/PR:
- C++ configure, build, and benchmark smoke run
- Go setup, build, and test
- Java setup, compile, and analyzer execution against sample data

## Example Benchmark Output
```text
=== Benchmark Results ===
events: 300000, dim: 32, keySpace: 50000
collisionless_table_us: 127498
hashed_bucket_baseline_us: 108570
latency_reduction_percent: 20.75
unique_embeddings_created: 49999
baseline_collision_rewrites: 525545
```

## Engineering Notes
- The C++ module isolates sparse feature table behavior and exposes a straightforward way to compare collisionless and bucketed storage strategies.
- The Go service models the online serving path where profile freshness and cosine similarity drive ranking.
- The Java analyzer provides deterministic latency summaries that can be attached to experiment notes and PRs.

## Resume-Ready Project Description
**TikTok Monolith Recommendation Architecture - Research Implementation | C++, Go, Java (Mar 2026)**  
Studied and implemented core components from TikTok's Monolith paper (ByteDance, 2022), including collisionless embedding tables and a reduced-scale realtime recommendation pipeline across C++ and Go. Benchmarked profile generation and inference behavior against baseline designs, observed ~20%+ latency improvements in representative workloads (with higher gains under heavier collision pressure), and documented distributed training/serving tradeoffs with supporting analysis tooling in Java.

## Next Extensions
- Add online training update stream with Kafka-compatible event ingestion.
- Add approximate nearest-neighbor retrieval stage before ranking.
- Publish benchmark trend dashboards with historical runs and experiment metadata.

---

If you're a recruiter or hiring manager: this project is intentionally designed to showcase **systems + ML infrastructure thinking**, not just model training.
