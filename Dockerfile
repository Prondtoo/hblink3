FROM python:3.14-alpine@sha256:9d944bbbe74e157fd2489f44c5217fdf29c5edde90a11f1a99626570ae0ce193 AS base
FROM base AS deps
COPY requirements.txt docker-constraints.txt /tmp/
RUN pip install --no-cache-dir --only-binary=:all: --target=/deps \
    -r /tmp/requirements.txt -c /tmp/docker-constraints.txt

FROM base
RUN apk upgrade --no-cache && python -m pip uninstall -y pip && adduser -D -u 54000 radio
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/deps
COPY --from=deps /deps /deps
COPY entrypoint /entrypoint
WORKDIR /opt/hblink3
COPY bridge.py hblink.py config.py log.py const.py ./
USER radio
ENTRYPOINT ["/entrypoint"]
