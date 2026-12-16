# Container image for the astrogui web version, for GCP Cloud Run.
# Build context is the web/ folder:
#   docker build -t astrogui web
#   docker run --rm -e PORT=8080 -p 8080:8080 astrogui

FROM python:3.13-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY app.py .
COPY static ./static

# Run as non-root
RUN useradd --system --no-create-home appuser
USER appuser

# Cloud Run injects PORT (default 8080); app.py reads PORT and binds to 0.0.0.0
ENV HOST=0.0.0.0 \
    PORT=8080
EXPOSE 8080

CMD ["python", "app.py"]
