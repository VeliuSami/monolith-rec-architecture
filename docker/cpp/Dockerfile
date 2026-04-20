FROM ubuntu:24.04

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY cpp/embedding_store /app/cpp/embedding_store

RUN cmake -S /app/cpp/embedding_store -B /app/cpp/embedding_store/build \
    && cmake --build /app/cpp/embedding_store/build

ENTRYPOINT ["/app/cpp/embedding_store/build/embedding_benchmark"]
