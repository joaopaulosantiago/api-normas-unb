FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/uv

WORKDIR /app
ENV PYTHONUNBUFFERED=1 UV_PROJECT_ENVIRONMENT=/venv PATH="/venv/bin:$PATH"

# Primeiro só as dependências: se o código mudar, esta parte não roda de novo
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .
RUN SECRET_KEY=so-para-montar python manage.py collectstatic --noinput

# Roda como usuário comum, não como administrador do container
RUN useradd --create-home api && mkdir -p media logs && chown -R api media logs
USER api

EXPOSE 8000
CMD ["sh", "-c", "python manage.py migrate && python manage.py importar_unidades && exec gunicorn config.wsgi --bind 0.0.0.0:8000 --workers 1 --threads 8 --timeout 180"]