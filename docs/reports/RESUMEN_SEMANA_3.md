# Resumen Semana 3 — MacroFit AI

**Fecha:** 11 Nov — 30 Nov 2026

## Lo que se hizo

### 1. Setup de tests (pytest + DB de test)
- Se configuró `pytest 9.2.0` con `requirements-dev.txt` separado del runtime.
- Se creó `macrofit_ai_test` (PostgreSQL) como base de datos aislada para pruebas.
- `backend/tests/conftest.py` con fixtures:
  - `db_session`: `create_all`/`drop_all` por test (aislamiento total; los servicios hacen `commit()`).
  - `client`: `TestClient` con override de `get_db` para usar la sesión de test.
- Se verificó el wiring con un smoke test y luego se implementaron tests reales.

### 2. Tests de integración de API
- **`tests/test_auth.py`:** registro (201), email duplicado (409), contraseña débil (422), login OK con token, login inválido (401), logout revoca token (204 + 401 posterior con detalle "Token revocado").
- **`tests/test_profile.py`:** GET sin perfil (404), POST crea (201), POST duplicado (409), GET con perfil (200), PATCH parcial (200, solo campos enviados), endpoints requieren auth (401/403).
- Resultado final: **12 passed**.

### 3. Alembic (migraciones)
- Se reconstruyó la configuración rota (`migrations/` solo tenía `__pycache__`).
- `alembic.ini` + `migrations/env.py` configurados para leer URL desde `settings` (`.env`) y usar `Base.metadata`.
- Se resolvió el problema de `%` en URL por `configparser` (`%%`) y se limpió `alembic_version` huérfana.
- Baseline inicial: `b85f950f2c68` (crea `users` y `profiles`).
- Segunda migración: `09530832a1c2` (crea `revoked_tokens`).

### 4. Logout robusto con blacklist JWT
- `create_access_token` ahora incluye `jti` (UUID) además de `sub` y `exp`.
- `decode_access_token` devuelve `{user_id, jti, exp}`.
- Modelo `RevokedToken` (`jti` único/indexado, `expires_at`, `revoked_at`).
- Repositorio `token_repository.py`: `is_token_revoked`, `revoke_token` (idempotente).
- Dependencias refactorizadas: `get_current_token_payload` (valida y comprueba blacklist) + `get_current_user` (resuelve usuario).
- Endpoint `POST /auth/logout` → `204 No Content`; tras logout el mismo token devuelve `401 Token revocado`.

## Verificación

| Área | Resultado |
|------|-----------|
| pytest | 12 passed, 0 failed |
| Alembic | `09530832a1c2 (head)` |
| Logout manual/integración | 204 y token revocado (401) |

## Lo que se aprendió

- **Tests de integración vs E2E:** `TestClient` ejercita la API en proceso contra DB real; no es E2E de navegador/app completa.
- **Aislamiento de tests:** con servicios que hacen `commit()`, `create_all/drop_all` por test es simple y seguro.
- **Alembic vs Git:** Git versiona código/archivos; Alembic versiona y aplica cambios de esquema sobre cada DB real.
- **Blacklist JWT:** JWT stateless no invalida tokens por sí solo; `jti` + tabla de revocados da logout inmediato.
- **Dependencias FastAPI:** refactorizar en `get_current_token_payload` evita duplicar validación y permite reutilizar el payload en logout.

## Pendiente para la próxima semana

1. Docker: `docker-compose.yml` + `Dockerfile`.
2. Fase 4: cálculo de calorías/macros (Mifflin-St Jeor) con SDD.
3. Revisar coherencia de capas (repositorios vs acceso directo en servicios).
