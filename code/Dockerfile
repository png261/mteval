# syntax=docker/dockerfile:1
# Analysis image of MTEval: the framework, the dataset checks and the paper's evaluation, with the package versions of
# the paper run (tools/repro/requirements-frozen.txt = experiments/full_v1/results/pip_freeze.txt).
# It reads the released packages; it does not rebuild them (that needs factory/release_v1/Dockerfile).
#
#   docker build -t mteval -f code/Dockerfile code
#   docker run --rm -v mteval-data:/data mteval                          # quick check (tools/repro/reproduce_all.sh)
#   docker run --rm -v mteval-data:/data mteval tools/repro/reproduce_all.sh --full
#
# /data holds the downloaded packages (MTEVAL_DATA_DIR); a named volume keeps them between runs.
FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
ENV MTEVAL_DATA_DIR=/data
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
WORKDIR /mteval/code
# dependencies first (cached layer), then the project
COPY tools/repro/requirements-frozen.txt tools/repro/requirements-frozen.txt
RUN sed '/^-e /d' tools/repro/requirements-frozen.txt > /tmp/req.txt && pip install -r /tmp/req.txt
COPY . .
RUN pip install --no-deps -e . && python -c "import mteval, numpy, scipy, pandas; print('mteval ready, numpy', numpy.__version__)"
VOLUME /data
ENTRYPOINT ["bash"]
CMD ["tools/repro/reproduce_all.sh", "--quick"]
