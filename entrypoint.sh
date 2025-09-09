#!/usr/bin/env sh
set -e

echo "Waiting for database..."
python - <<'PY'
import time, sys
import sqlalchemy as sa
from app.core.config import settings
for i in range(60):
    try:
        sa.create_engine(settings.database_url, pool_pre_ping=True).connect().close()
        print("DB is reachable.")
        sys.exit(0)
    except Exception as e:
        time.sleep(1)
print("DB is NOT reachable in time.", file=sys.stderr)
sys.exit(1)
PY

echo "Running migrations..."
alembic upgrade head

echo "Starting app..."

exec gunicorn -k uvicorn.workers.UvicornWorker -w ${WORKERS:-2} -b 0.0.0.0:8000 app.main:app
