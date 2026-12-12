FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY integrators.py main.py ./
COPY tests/ ./tests/
USER 10001:10001
CMD ["python", "main.py"]
