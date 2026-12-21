FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PDM_VENV_IN_PROJECT=1 \
    PDM_CHECK_UPDATE=false \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN pip install --no-cache-dir pdm

COPY pyproject.toml pdm.lock README.md ./
COPY src ./src

RUN pdm install --prod

EXPOSE 8080

ENTRYPOINT ["python", "-m", "user_backend"]
