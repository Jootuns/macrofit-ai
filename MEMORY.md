# MEMORY.md — MacroFit AI

Memoria del proyecto entre sesiones. Máximo ~50 líneas: resume o elimina lo que ya no aporte.

## Estado actual

- Backend en Fase 3 de 14: auth completo (registro, login, JWT, logout con blacklist).
- Perfil completo: GET, POST (crear) y PATCH /users/me/profile.
- Tests (pytest + TestClient): auth, logout y perfil cubiertos; DB de test separada (`macrofit_ai_test`) con `create_all/drop_all` por test.
- Alembic configurado con baseline (`b85f950f2c68`) y migración `revoked_tokens` (`09530832a1c2`).
- Arquitectura en capas: api → services → repositories → models.
- Sin Docker ni CI/CD todavía.

## Decisiones (y por qué)

- Arquitectura en capas: separa HTTP de lógica de negocio, facilita testear.
- JWT sin refresh token: el MVP no lo necesita; limitación documentada.
- Argon2id para contraseñas: estándar actual, más seguro que bcrypt.
- CORS abierto en desarrollo; restringir en producción.

## Aprendizajes y errores a evitar

- Imports Python: estándar → terceros → propios → circular (TYPE_CHECKING).
- `datetime.utcnow()` deprecado: usar `datetime.now(timezone.utc)`.
- `Session` va en `sqlalchemy.orm`, no en `sqlalchemy`.
- `relationship(back_populates=...)` apunta al nombre del OTRO lado (User.profile ↔ Profile.user).
- Verificar `user.is_active` en cada request, no solo al registrar.
- SQLAlchemy: `default=lambda: ...` para callables.
- Orden en auth: token → user_id → buscar → existe → activo.
- PEP 8: 2 líneas entre funciones, espacio tras `#`, sin trailing whitespace.
- Probar endpoints con uvicorn real, no solo con import checks.
- Tests: DB separada + fixtures que crean/borran esquema por test; override de `get_db`; no mezclar deps de dev en `requirements.txt`.
- Alembic: `env.py` usa `settings`/`Base.metadata`; escapar `%` en URL (`%%`) por configparser; si DB ya tiene tablas, `stamp`/baseline con cuidado.
- Logout JWT robusto: añadir `jti` al token, guardar revocados en `revoked_tokens` y comprobar blacklist en la dependencia de auth.
- Nunca loguear datos sensibles.

## Próximos pasos

1. Docker: docker-compose.yml + Dockerfile.
2. Fase 4: cálculo de calorías/macros (Mifflin-St Jeor) con SDD.
3. Revisar/refactorizar coherencia de capas (repositorios vs servicios) antes de escalar.

## Herramientas configuradas

- Custom Commands: `/feature`, `/review`, `/refactor`.
- Informes semanales en Markdown en `docs/reports/`.
