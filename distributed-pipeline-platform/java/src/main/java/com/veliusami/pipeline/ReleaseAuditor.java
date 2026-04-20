package com.veliusami.pipeline;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class ReleaseAuditor {
    private static final Pattern EVENT_COUNT = Pattern.compile("\"event_count\"\\s*:\\s*(\\d+)");
    private static final Pattern ANOMALY_RATE = Pattern.compile("\"anomaly_rate\"\\s*:\\s*([0-9.]+)");
    private static final Pattern SAFEGUARD_PASS = Pattern.compile("\"pass\"\\s*:\\s*(true|false)");

    public static void main(String[] args) throws IOException {
        if (args.length != 1) {
            System.err.println("Usage: java ReleaseAuditor <manifest.json>");
            System.exit(1);
        }

        String json = Files.readString(Path.of(args[0]));
        long eventCount = extractLong(EVENT_COUNT, json);
        double anomalyRate = extractDouble(ANOMALY_RATE, json);
        boolean releasePass = extractBoolean(SAFEGUARD_PASS, json);

        System.out.printf("event_count=%d%n", eventCount);
        System.out.printf("anomaly_rate=%.4f%n", anomalyRate);
        System.out.printf("release_safeguard_pass=%s%n", releasePass);

        // Add one independent audit policy beyond pipeline output for defense-in-depth.
        boolean auditorPolicyPass = eventCount >= 100_000 && anomalyRate <= 0.025;
        System.out.printf("auditor_policy_pass=%s%n", auditorPolicyPass);

        if (!releasePass || !auditorPolicyPass) {
            System.err.println("RELEASE BLOCKED: safeguard policy failed");
            System.exit(2);
        }
        System.out.println("RELEASE APPROVED");
    }

    private static long extractLong(Pattern pattern, String input) {
        Matcher matcher = pattern.matcher(input);
        if (!matcher.find()) {
            throw new IllegalArgumentException("Missing required field for long: " + pattern);
        }
        return Long.parseLong(matcher.group(1));
    }

    private static double extractDouble(Pattern pattern, String input) {
        Matcher matcher = pattern.matcher(input);
        if (!matcher.find()) {
            throw new IllegalArgumentException("Missing required field for double: " + pattern);
        }
        return Double.parseDouble(matcher.group(1));
    }

    private static boolean extractBoolean(Pattern pattern, String input) {
        Matcher matcher = pattern.matcher(input);
        if (!matcher.find()) {
            throw new IllegalArgumentException("Missing required field for boolean: " + pattern);
        }
        return Boolean.parseBoolean(matcher.group(1));
    }
}
