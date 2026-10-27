FROM debian:trixie-slim

# Install system essentials & Git
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user (UID 1000) to match your host user cleanly
ARG USERNAME=dev
ARG UID=1000
RUN useradd -m -u ${UID} -s /bin/bash ${USERNAME}

USER ${USERNAME}
ENV PATH="/home/${USERNAME}/.local/bin:$PATH"

# Install 'uv' using their official standalone installer script
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
