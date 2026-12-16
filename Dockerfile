# Obraz pro nasazení na server. Místně stačí python app.py, viz README.
# Python 3.12 jako v kurzu; slim varianta stačí, všechny balíčky mají hotové wheely.
FROM python:3.12-slim

# Bez .pyc souborů (kořenový souborový systém je v k8s jen pro čtení)
# a bez bufferování výstupu, aby logy byly hned vidět v kubectl logs.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# gunicorn je jen pro server, proto není v requirements.txt (ten je stejný jako v kurzu).
COPY requirements.txt .
RUN pip install -r requirements.txt gunicorn==23.0.0

COPY app.py .
COPY dashboard/ dashboard/

# Neprivilegovaný uživatel s číselným UID, aby prošlo runAsNonRoot v k8s.
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin dashboard
USER 10001

EXPOSE 8050

# Data se načítají z CDN při startu každého workeru, proto delší timeout.
# Heartbeat workerů jde do /dev/shm, /tmp je v k8s prázdný emptyDir.
CMD ["gunicorn", "--bind", "0.0.0.0:8050", "--workers", "2", "--timeout", "60", \
     "--worker-tmp-dir", "/dev/shm", "--access-logfile", "-", "app:server"]
