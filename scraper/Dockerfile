FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app
COPY pyproject.toml ./
RUN pip install uv && uv pip install --system -e "."
COPY . .
CMD ["python", "-m", "scraper.main"]
