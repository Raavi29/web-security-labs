# The FIXED build only. The breakable build is a local teaching target and is
# never containerised for anything that could be exposed.
FROM python:3.13-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 GLASSHOUSE_IN_CONTAINER=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY glasshouse/ ./glasshouse/
EXPOSE 5002
CMD ["python", "-m", "glasshouse", "serve", "fixed", "--host", "0.0.0.0", "--port", "5002"]
