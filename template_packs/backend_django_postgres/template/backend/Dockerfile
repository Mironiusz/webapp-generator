FROM python:3.13-slim-trixie AS base

RUN useradd --system --user-group --no-create-home app

WORKDIR /usr/src/app

COPY pyproject.toml ./

RUN python -m pip install --no-cache-dir --root-user-action=ignore . \
    && rm -rf build backend.egg-info

FROM base AS test

RUN python -m pip install --no-cache-dir --root-user-action=ignore ".[dev]" \
    && rm -rf build backend.egg-info \
    && chown app:app /usr/src/app

COPY . .

USER app

CMD ["python", "-m", "pytest"]

FROM base AS source

COPY . .

RUN rm -rf tests

FROM base AS runtime

COPY --from=source /usr/src/app ./

USER app

EXPOSE 8000

CMD ["python", "-m", "gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--threads", "4", "--no-control-socket", "--access-logfile", "-", "--access-logformat", "%(t)s \"%(r)s\" %(s)s %(M)sms"]
