# Toy service image. No build-time network fetch, no run-time dependency.
FROM python:3.12-slim

WORKDIR /app
COPY app.py .

ENV PYTHONUNBUFFERED=1
EXPOSE 8080

# Runs with --network none in the judging container: the app must not need the internet.
CMD ["python", "app.py", "--port", "8080"]
