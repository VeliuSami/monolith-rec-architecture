FROM golang:1.22-alpine AS build

WORKDIR /app
COPY go/realtime_gateway /app
RUN go build -o /bin/realtime-gateway .

FROM alpine:3.20
COPY --from=build /bin/realtime-gateway /usr/local/bin/realtime-gateway
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/realtime-gateway"]
