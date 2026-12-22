FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src/ ./src/
COPY data/sample_crime_data.csv ./data/sample_crime_data.csv
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir . \
    && useradd --create-home --uid 10001 crave

USER crave
ENTRYPOINT ["crave"]
CMD ["data/sample_crime_data.csv"]
