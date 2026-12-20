FROM python:3.10-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.10 /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --group dev --no-install-project

COPY README.md ./
COPY src ./src
COPY tests ./tests
RUN uv sync --locked --group dev

CMD ["uv", "run", "--no-sync", "pytest", "-q"]
