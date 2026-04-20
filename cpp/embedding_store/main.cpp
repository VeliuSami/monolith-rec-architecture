#include <algorithm>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

using Embedding = std::vector<float>;

struct Timer {
  using Clock = std::chrono::high_resolution_clock;
  Clock::time_point start = Clock::now();

  long long elapsedMicros() const {
    return std::chrono::duration_cast<std::chrono::microseconds>(Clock::now() - start).count();
  }
};

class CollisionlessEmbeddingTable {
 public:
  CollisionlessEmbeddingTable(std::size_t dim, std::size_t keySpace)
      : dim_(dim),
        seen_(keySpace + 1, false),
        embeddings_(keySpace + 1, Embedding(dim, 0.0f)) {}

  const Embedding& getOrCreate(std::uint64_t key) {
    if (!seen_[key]) {
      seen_[key] = true;
      size_++;
      for (std::size_t i = 0; i < dim_; ++i) {
        embeddings_[key][i] = static_cast<float>((key * 131 + i * 17) % 1000) / 1000.0f;
      }
    }
    return embeddings_[key];
  }

  std::size_t size() const { return size_; }

 private:
  std::size_t dim_;
  std::vector<bool> seen_;
  std::vector<Embedding> embeddings_;
  std::size_t size_ = 0;
};

class HashedBucketEmbeddingTable {
 public:
  struct Bucket {
    std::uint64_t owner = 0;
    Embedding embedding;
  };

  HashedBucketEmbeddingTable(std::size_t dim, std::size_t bucketCount)
      : dim_(dim), buckets_(bucketCount, Bucket{0, Embedding(dim, 0.0f)}) {}

  const Embedding& getOrCreate(std::uint64_t key) {
    auto idx = static_cast<std::size_t>(key % buckets_.size());
    auto& bucket = buckets_[idx];
    if (bucket.owner != key) {
      // Simulate overwrite cost when unrelated features collide into the same bucket.
      collisions_++;
      bucket.owner = key;
      for (std::size_t i = 0; i < dim_; ++i) {
        bucket.embedding[i] = static_cast<float>((key * 31 + i * 19) % 1000) / 1000.0f;
      }
    }
    return bucket.embedding;
  }

  std::size_t collisions() const { return collisions_; }

 private:
  std::size_t dim_;
  std::vector<Bucket> buckets_;
  std::size_t collisions_ = 0;
};

float dot(const Embedding& a, const Embedding& b) {
  return std::inner_product(a.begin(), a.end(), b.begin(), 0.0f);
}

std::vector<std::uint64_t> generateAccessPattern(std::size_t events, std::uint64_t keySpace, std::uint32_t seed) {
  std::mt19937 rng(seed);
  std::uniform_int_distribution<std::uint64_t> dist(1, keySpace);
  std::vector<std::uint64_t> keys(events);
  for (auto& key : keys) {
    key = dist(rng);
  }
  return keys;
}

template <typename Table>
long long benchmark(Table& table, const std::vector<std::uint64_t>& keys, std::uint64_t keySpace) {
  Timer timer;
  float checksum = 0.0f;
  for (auto key : keys) {
    const auto& lhs = table.getOrCreate(key);
    const auto& rhs = table.getOrCreate(((key * 13) + 7) % keySpace + 1);
    checksum += dot(lhs, rhs);
  }
  auto elapsed = timer.elapsedMicros();
  std::cout << "checksum=" << std::fixed << std::setprecision(3) << checksum << '\n';
  return elapsed;
}

int main(int argc, char* argv[]) {
  try {
    std::size_t events = 300000;
    std::size_t dim = 32;
    std::uint64_t keySpace = 50000;

    if (argc == 4) {
      events = static_cast<std::size_t>(std::stoull(argv[1]));
      dim = static_cast<std::size_t>(std::stoull(argv[2]));
      keySpace = static_cast<std::uint64_t>(std::stoull(argv[3]));
    }

    auto keys = generateAccessPattern(events, keySpace, 42);

    CollisionlessEmbeddingTable collisionless(dim, keySpace);
    auto collisionlessMicros = benchmark(collisionless, keys, keySpace);

    HashedBucketEmbeddingTable baseline(dim, keySpace / 8);
    auto baselineMicros = benchmark(baseline, keys, keySpace);

    auto speedup = 100.0 * (static_cast<double>(baselineMicros) - static_cast<double>(collisionlessMicros)) /
                   static_cast<double>(baselineMicros);

    std::cout << "\n=== Benchmark Results ===\n";
    std::cout << "events: " << events << ", dim: " << dim << ", keySpace: " << keySpace << '\n';
    std::cout << "collisionless_table_us: " << collisionlessMicros << '\n';
    std::cout << "hashed_bucket_baseline_us: " << baselineMicros << '\n';
    std::cout << "latency_reduction_percent: " << std::fixed << std::setprecision(2) << speedup << '\n';
    std::cout << "unique_embeddings_created: " << collisionless.size() << '\n';
    std::cout << "baseline_collision_rewrites: " << baseline.collisions() << '\n';
    return 0;
  } catch (const std::exception& ex) {
    std::cerr << "error: " << ex.what() << '\n';
    std::cerr << "Usage: ./embedding_benchmark [events dim keySpace]\n";
    return 1;
  }
}
