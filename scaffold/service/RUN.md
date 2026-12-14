# RUN — clean container, no network

The submission is judged by starting this from a clean container with outbound network
switched off. Keep every step below working after each change.

## Build

```sh
docker build -t df-service:latest .
```

## Run

```sh
docker run --rm --network none -p 8080:8080 df-service:latest
```

## Check

```sh
curl -s http://127.0.0.1:8080/health
# {"ok": true, "service": "toy-service", "version": "0.1.0"}
```

## Without Docker (same code path)

```sh
python3 app.py --port 8080
curl -s http://127.0.0.1:8080/health
```

## Rules this file is responsible for

- No dependency installed at run time. Everything needed is in the image (`pip install`
  happens at build time at the latest, and the app must not reach the network).
- No external service, model or API called at start-up.
- The port is printed on start, and the process stays in the foreground.
- If a step changes, change this file in the same room message as the code change.
