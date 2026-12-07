#!/usr/bin/env bash
# Демонстрация двух операций. Требует запущенного приложения:
#   uvicorn app.main:app --port 8080
set -euo pipefail

BASE_URL="${BASE_URL:-http://127.0.0.1:8080}"

echo "1. Здоровье"
curl -sS "$BASE_URL/health"
echo

echo "2. Сохранить анкету"
curl -sS -X PUT "$BASE_URL/api/v1/anketa" \
  -H 'Content-Type: application/json' \
  -d '{
    "series": "72 26",
    "number": "000001",
    "issue_date": "2026-11-01",
    "region": "72",
    "profession": "Водитель автомобиля",
    "contract_kind": "трудовой",
    "contract_date": "2026-11-05",
    "rvp_number": "РВП-001",
    "rvp_issue_date": "2026-12-01"
  }'
echo

echo "3. Запросить дорожную карту"
curl -sS "$BASE_URL/api/v1/roadmap"
echo
