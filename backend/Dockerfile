# Base image matches the Python version this backend was built and
# tested against.
FROM python:3.12-slim

WORKDIR /app

# System packages Playwright's Chromium needs to run headless in a
# container. Installed manually rather than via `playwright install
# --with-deps` because that script's package list is for Debian
# Bookworm and a couple of names changed on Trixie (python:3.12-slim's
# current base): libasound2 -> libasound2t64 (the time64 ABI
# transition), and the Ubuntu font packages it also asks for aren't in
# Debian's repos at all, so fonts-unifont substitutes for those.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    fonts-liberation \
    fonts-unifont \
    libasound2t64 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libcairo2 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgbm1 \
    libglib2.0-0 \
    libnspr4 \
    libnss3 \
    libpango-1.0-0 \
    libx11-6 \
    libxcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    libxshmfence1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Downloads the Chromium binary only - the OS libraries it needs are
# already installed above, so this skips straight past the part of
# `playwright install --with-deps` that doesn't work on this base image.
RUN playwright install chromium

COPY . .

# Render (and most hosts) inject $PORT at runtime rather than fixing it
# at build time, so the bind address has to come from the environment -
# hardcoding 8000 here would work locally but fail on the actual host.
ENV PORT=8000
EXPOSE 8000

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
