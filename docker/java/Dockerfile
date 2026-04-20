FROM maven:3.9.8-eclipse-temurin-17 AS build

WORKDIR /app
COPY java/latency_analyzer /app
RUN mvn -q -DskipTests package

FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /app/target/latency-analyzer-1.0.0.jar /app/latency-analyzer.jar
COPY data/latency_samples_ms.log /app/data/latency_samples_ms.log
ENTRYPOINT ["java", "-jar", "/app/latency-analyzer.jar", "/app/data/latency_samples_ms.log"]
