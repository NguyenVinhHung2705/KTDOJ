FROM python:3.12-slim-bookworm AS built
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends g++ libseccomp-dev \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/judge
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt "setuptools<81" "cython<3.2"
COPY setup.py pyproject.toml README.md ./
COPY dmoj/ dmoj/
RUN DMOJ_PARALLEL=2 python setup.py build_ext --inplace \
    && python -c "from dmoj.cptbox import _cptbox; from dmoj.checkers import _checker"
FROM built AS worker
ENV PYTHONPATH=/opt/judge HOME=/tmp
RUN mkdir /exchange /testdata && chown 10001:10001 /exchange /testdata
USER 10001:10001
WORKDIR /runner
COPY --from=bridge *.py ./judge_bridge/
COPY --from=fixtures worker.py ./
CMD ["python", "worker.py"]

FROM built AS smoke
ENV PYTHONPATH=/opt/judge HOME=/tmp
USER 10001:10001
WORKDIR /probe
COPY --from=bridge *.py ./judge_bridge/
COPY --from=fixtures judge.yml ./
COPY --from=fixtures problems/ ./problems/
COPY --from=fixtures smoke.py ./
CMD ["python", "smoke.py"]
