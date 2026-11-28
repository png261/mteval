# ==============================================================================
# MTEval Artifact Evaluation Docker Container
# Standardized environment for replicating all MTEval empirical benchmarks
# ==============================================================================
FROM ubuntu:22.04

LABEL maintainer="MTEval Research Team <research@mteval.org>"
LABEL description="Standardized reproducibility container for MTEval Benchmark & Adequacy Criteria Evaluation"

# Non-interactive installation
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# Install system dependencies, C toolchain, and Python 3.11
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    gcovr \
    make \
    curl \
    git \
    tar \
    gzip \
    software-properties-common \
    ca-certificates \
    && add-apt-repository ppa:deadsnakes/ppa -y \
    && apt-get update && apt-get install -y --no-install-recommends \
    python3.11 \
    python3.11-venv \
    python3.11-dev \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set python3.11 as default python
RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1 \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1

# Install pip via get-pip
RUN curl -sS https://bootstrap.pypa.io/get-pip.py | python3.11

# Set workspace
WORKDIR /workspace/mteval

# Copy project files
COPY pyproject.toml README.md ./
COPY mteval/ mteval/
COPY docs/ docs/
COPY tests/ tests/
COPY tools/ tools/

# Install mteval and test dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e . && \
    pip install --no-cache-dir pytest pytest-cov

# Set environment variables for dataset cache
ENV MTEVAL_CACHE_DIR=/workspace/.cache/mteval

# Default command: run unit tests and display help
CMD ["/bin/bash", "-c", "pytest tests/ -v && echo '' && mteval --help && echo '' && echo 'Container ready! Run: tools/repro/reproduce_all.sh' && /bin/bash"]
