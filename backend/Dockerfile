# Base image matches the Python version this backend was built and
# tested against.
FROM python:3.12-slim

WORKDIR /app

# System packages Playwright's Chromium needs to actually launch inside
# a minimal container - `--with-deps` below installs these via apt, but
# apt itself needs to exist first, which python:slim doesn't guarantee
# ca-certificates for outbound HTTPS.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Downloads the actual Chromium binary Playwright drives, plus the OS
# libraries it needs to run headless in a container (font rendering,
# graphics libs, etc.) that aren't present in a bare python:slim image.
RUN playwright install --with-deps chromium

COPY . .

# Render (and most hosts) inject $PORT at runtime rather than fixing it
# at build time, so the bind address has to come from the environment -
# hardcoding 8000 here would work locally but fail on the actual host.
ENV PORT=8000
EXPOSE 8000

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
