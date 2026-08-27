#!/usr/bin/env bash
# Aplica todo el esquema de base de datos contra el contenedor `db` de
# docker-compose, usando directamente los archivos versionados en database/
# (no duplica DDL inline: si el repo cambia, este script no puede divergir).
set -euo pipefail

source .env

run_sql_dir() {
    local dir="$1"
    if [ -d "$dir" ]; then
        for f in $(find "$dir" -maxdepth 1 -name '*.sql' | sort); do
            echo "-> Aplicando $f"
            docker compose exec -T db psql -v ON_ERROR_STOP=1 -v app_db_password="$APP_DB_PASSWORD" \
                -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /dev/stdin < "$f"
        done
    fi
}

echo "1. Esperando a que Postgres esté listo..."
until docker compose exec -T db pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" >/dev/null 2>&1; do
    sleep 1
done

echo "2. Migraciones (schema, índices, tablas nuevas)..."
run_sql_dir database/migrations

echo "3. Funciones transaccionales..."
run_sql_dir database/functions

echo "4. Políticas RLS + rol de aplicación..."
run_sql_dir database/policies

echo "5. Vistas..."
run_sql_dir database/views

echo "6. Procedimientos almacenados..."
run_sql_dir database/procedures

echo "7. Triggers..."
run_sql_dir database/triggers

echo "8. Datos semilla (seed)..."
run_sql_dir database/seed

echo "9. Verificando tablas creadas..."
docker compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "\dt"

echo "¡Inicialización de base de datos completada con éxito!"
