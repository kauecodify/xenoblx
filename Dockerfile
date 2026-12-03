FROM python:3.12-slim AS core-build
WORKDIR /build
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*
COPY core/pyproject.toml core/README.md ./
COPY core/src ./src
RUN pip install --no-cache-dir .

FROM python:3.12-slim AS app-build
WORKDIR /build
COPY --from=core-build /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=core-build /usr/local/bin /usr/local/bin
COPY app/pyproject.toml ./app/
COPY app/src ./app/src
RUN pip install --no-cache-dir ./app

FROM python:3.12-slim AS runtime
WORKDIR /srv
ENV PYTHONUNBUFFERED=1 XENOBLX_API_KEY=xenoblx-local-key XENOBLX_FRONTEND_DIR=/srv/frontend
COPY --from=app-build /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=app-build /usr/local/bin /usr/local/bin
COPY app/frontend ./frontend
EXPOSE 8000
CMD ["uvicorn", "xenoblx_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
