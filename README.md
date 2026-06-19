# iGaming Aggregator

An open source **game aggregator** written in **Python** with **FastAPI**, inspired by [Valkyrie](https://github.com/valkyrie-fnd/valkyrie). It exposes operator and provider APIs for game launch, balance, debit, credit, refund, and rollback—dockerized and ready to extend with more game providers and PAM backends.

## Features

- **Operator API** – Endpoints for the casino/operator: game launch, balance, debit (stake), credit (win), refund, rollback, per provider.
- **Provider API** – Per-provider routes for callbacks/webhooks from game providers.
- **PAM (Player Account Management)** – Pluggable wallet backend: `mock` (in-memory) or `generic_http` (remote PAM service).
- **Config-driven** – YAML config with env variable substitution; enable/disable providers and choose PAM type.
- **Docker** – Dockerfile and docker-compose for local run; optional PAM stub for testing.

## Quick start

### Local (no Docker)

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
# source .venv/bin/activate  # Linux/macOS
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API: http://localhost:8000  
- Swagger: http://localhost:8000/docs  
- Health: http://localhost:8000/health  

### Docker

```bash
docker compose up --build
```

Then open http://localhost:8000/docs. Default config uses **mock PAM** and the **example** provider; no external services required.

### Custom config

Copy `configs/config.example.yml` to `configs/config.yml`, set `CONFIG_PATH` or mount the file in Docker:

```bash
docker run -v /absolute/path/config.yml:/app/configs/config.yml -p 8000:8000 aggregator
```

## Configuration

| Section    | Description |
|-----------|-------------|
| `server`  | Host, port, `operator_prefix` (e.g. `/operator`), `provider_prefix` (e.g. `/provider`). |
| `pam`     | `type`: `mock` or `generic_http`. For `generic_http`: `base_url`, `timeout_seconds`. |
| `providers` | List of `name`, `enabled`, `config` per provider (e.g. `example`, and your own). |

Env substitution in YAML: use `${VAR}` or `${VAR:-default}`.

## API overview

- **Operator** – Prefix: `/operator/{provider}` (e.g. `/operator/example`).
  - `POST /game/launch` – Launch game (returns URL/session).
  - `POST /balance` – Player balance.
  - `POST /debit` – Stake.
  - `POST /credit` – Win.
  - `POST /refund` – Refund debit.
  - `POST /rollback` – Rollback credit.

- **Provider** – Prefix: `/provider/{provider}` (e.g. `/provider/example`).
  - Provider-specific webhooks/callbacks (e.g. `/provider/example/webhook/round`).

## Project structure

```
aggregator/
├── app/
│   ├── config.py       # YAML config + env substitution
│   ├── main.py         # FastAPI app entry
│   ├── routes.py       # Register operator + provider routes
│   ├── pam/            # PAM client interface + mock + generic_http
│   ├── provider/       # Base provider + registry + example provider
│   └── schemas/        # Operator and PAM request/response models
├── configs/
│   ├── config.yml      # Default (mock PAM + example)
│   └── config.example.yml
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Adding a new game provider

1. Create `app/provider/your_provider/` with a class extending `BaseGameProvider`.
2. Implement `_register_operator_routes` (and optionally `_register_provider_routes`).
3. Register in `app/provider/registry.py`: `PROVIDER_CLASSES["your_provider"] = YourProvider`.
4. Add an entry under `providers` in `config.yml` with `name: your_provider`, `enabled: true`, and any `config`.

## Adding a new PAM backend

1. Implement `PamClient` in `app/pam/` (see `app/pam/base.py`).
2. In `app/pam/factory.py`, handle your `config.pam.type` and return the new client.
3. Set `pam.type` in config to that value.

## License

MIT.
