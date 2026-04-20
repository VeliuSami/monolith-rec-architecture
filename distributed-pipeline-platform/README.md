# Distributed Data Pipeline Platform

Compact portfolio project for candidate generation + training example generation with online anomaly detection and release safeguards.

## Tech
- Python 3: pipeline execution and feature/label generation
- Java 17: independent release auditor (defense-in-depth check)

## What It Does
- Processes **120K interaction records** (generated dataset)
- Produces:
  - `output/candidates.csv`
  - `output/training_examples.csv`
  - `output/manifest.json`
- Detects anomalies in dwell-time behavior and blocks unsafe releases

## Quick Run

Generate data:
```bash
python3 python/generate_data.py
```

Run pipeline:
```bash
python3 python/pipeline.py
```

Compile Java auditor:
```bash
cd java
mvn -q -DskipTests compile
```

Run Java auditor:
```bash
java -cp target/classes com.veliusami.pipeline.ReleaseAuditor ../output/manifest.json
```

## Interesting Bits Added
- **Release safeguard gate** in Python with threshold checks:
  - min records processed
  - anomaly rate bound
  - candidate volume sanity
- **Independent Java audit policy** to validate manifest results before release.

This models a real-world pattern: separate pipeline generation from policy enforcement for safer deployments.
