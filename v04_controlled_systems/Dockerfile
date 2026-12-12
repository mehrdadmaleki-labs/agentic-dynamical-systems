FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/matplotlib
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY control.py main.py dashboard.py dashboard.html ./
COPY tests/ ./tests/
RUN mkdir /output && chown 10001:10001 /output
USER 10001:10001
CMD ["python", "main.py"]
