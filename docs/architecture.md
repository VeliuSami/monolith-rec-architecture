# TikTok Monolith-Inspired Architecture (Reduced Scale)

## Objective
Reproduce core ideas from ByteDance's Monolith paper in a portfolio-scale system:
- collisionless embedding tables for sparse features,
- online feature/profile updates,
- low-latency candidate generation,
- benchmarking and latency analysis.

## Components

### 1) `cpp/embedding_store`
- Implements two table designs:
  - `CollisionlessEmbeddingTable`: each feature id maps to its own embedding.
  - `HashedBucketEmbeddingTable`: many ids share fixed buckets (collision-prone baseline).
- Runs synthetic access patterns and outputs comparative latency numbers.

### 2) `go/realtime_gateway`
- Simulates online recommendation serving.
- Maintains globalized user profiles (interest vectors).
- Exposes `/recommend` endpoint for top-N creator retrieval using cosine similarity + freshness boost.

### 3) `java/latency_analyzer`
- Reads raw latency logs and computes min/mean/p50/p95/p99/max.
- Produces concise metrics for reporting and iteration loops.

## Data Flow
1. Feature ids arrive in online traffic simulation.
2. Embeddings are looked up/created in C++ store.
3. Go gateway uses globalized profile vectors for candidate generation.
4. Latency observations are logged and analyzed in Java.

## Why This Is Useful
- Demonstrates system thinking across languages and runtime layers.
- Makes recommendation architecture tangible for interviews and technical discussions.
- Separates serving path performance from analytics/reporting path for clear tradeoff analysis.
