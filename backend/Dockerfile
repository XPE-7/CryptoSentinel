# Base image matches the Python version this backend was built and
# tested against.
FROM python:3.12-slim

WORKDIR /app

# Install ca-certificates for outbound HTTPS, then install all system-level
# dependencies that Playwright's Chromium needs to run headless in a container.
# We do this manually instead of using `playwright install --with-deps` because
# that script references old package names that don't exist in Debian Trixie.
# Notes on Debian Trixie (python:3.12-slim) package naming:
#   ttf-unifont / ttf-ubuntu-font-family -> fonts-unifont (ubuntu fonts not in Debian)
#   libasound2 -> libasound2t64 (time64 ABI transition in Trixie)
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
                                                                                                    
                                                                                                    # Download the Chromium binary only (OS deps already installed above).
                                                                                                    RUN playwright install chromium
                                                                                                    
                                                                                                    COPY . .
