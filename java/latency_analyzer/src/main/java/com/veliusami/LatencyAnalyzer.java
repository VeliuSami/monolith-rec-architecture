package com.veliusami;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class LatencyAnalyzer {
    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            System.err.println("Usage: mvn -q exec:java -Dexec.mainClass=com.veliusami.LatencyAnalyzer -Dexec.args=\"<path-to-latency-log>\"");
            System.exit(1);
        }

        Path path = Path.of(args[0]);
        List<Long> samples = parseLatencyLog(path);
        if (samples.isEmpty()) {
            System.out.println("No latency samples found.");
            return;
        }

        Collections.sort(samples);
        long p50 = percentile(samples, 50);
        long p95 = percentile(samples, 95);
        long p99 = percentile(samples, 99);
        long min = samples.get(0);
        long max = samples.get(samples.size() - 1);
        double mean = samples.stream().mapToLong(v -> v).average().orElse(0.0);

        System.out.printf("samples=%d%n", samples.size());
        System.out.printf("min_ms=%d%n", min);
        System.out.printf("mean_ms=%.2f%n", mean);
        System.out.printf("p50_ms=%d%n", p50);
        System.out.printf("p95_ms=%d%n", p95);
        System.out.printf("p99_ms=%d%n", p99);
        System.out.printf("max_ms=%d%n", max);
    }

    static List<Long> parseLatencyLog(Path path) throws IOException {
        List<Long> samples = new ArrayList<>();
        for (String line : Files.readAllLines(path)) {
            String trimmed = line.trim();
            if (trimmed.isEmpty() || trimmed.startsWith("#")) {
                continue;
            }
            samples.add(Long.parseLong(trimmed));
        }
        return samples;
    }

    static long percentile(List<Long> sorted, int pct) {
        if (sorted.isEmpty()) {
            return 0;
        }
        int index = (int) Math.ceil((pct / 100.0) * sorted.size()) - 1;
        index = Math.max(0, Math.min(index, sorted.size() - 1));
        return sorted.get(index);
    }
}
