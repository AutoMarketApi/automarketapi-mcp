FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY automarketapi_mcp ./automarketapi_mcp

RUN pip install --no-cache-dir .

ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["automarketapi-mcp"]
