CPP_BUILD_DIR := cpp/embedding_store/build

.PHONY: all cpp go java clean

all: cpp

cpp:
	cmake -S cpp/embedding_store -B $(CPP_BUILD_DIR)
	cmake --build $(CPP_BUILD_DIR)

go:
	cd go/realtime_gateway && go run .

java:
	cd java/latency_analyzer && mvn -q compile exec:java -Dexec.mainClass=com.veliusami.LatencyAnalyzer -Dexec.args="../../data/latency_samples_ms.log"

clean:
	rm -rf $(CPP_BUILD_DIR)
