# Hardened Kali Linux Container for Project Aegis
FROM kalilinux/kali-rolling:latest

# Prevent interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Update and install core packages
RUN apt-get update && apt-get install -y \
    # Core utilities
    python3 \
    python3-pip \
    python3-venv \
    git \
    curl \
    wget \
    netcat-traditional \
    tmux \
    htop \
    vim \
    nano \
    # Security tools
    nmap \
    masscan \
    ffuf \
    metasploit-framework \
    afl++ \
    ghidra \
    john \
    hashcat \
    sqlmap \
    gobuster \
    dirb \
    nuclei \
    amass \
    # Required libraries
    libxml2-dev \
    libxslt1-dev \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages for MCP server
RUN pip3 install --no-cache-dir --break-system-packages \
    mcp \
    fastapi \
    uvicorn \
    pydantic \
    xmltodict \
    jsonschema \
    requests \
    psutil \
    pyghidra

# Create non-root user
RUN groupadd kali && useradd -m -s /bin/bash -u 1000 aegis && \
    usermod -aG kali aegis

# Create necessary directories
RUN mkdir -p /app/mcp-server /app/config /shared /tmp/scans /tmp/exploits && \
    chown -R aegis:aegis /app /shared /tmp/scans /tmp/exploits

# Switch to non-root user
USER aegis
WORKDIR /app


# Copy startup script
COPY --chown=aegis:aegis start.sh /app/start.sh
RUN chmod +x /app/start.sh

# Expose MCP server port
EXPOSE 8080

# Set entrypoint
ENTRYPOINT ["/app/start.sh"]