# python-service

Flask-сервіс з одним endpoint: `GET /health` → `{"status": "ok", "version": "<APP_VERSION>"}`.

Версія береться зі змінної середовища `APP_VERSION` (за замовчуванням `dev`).

## Команди

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"

ruff check .                                # лінтинг
ruff format --check .                       # перевірка форматування
pytest --junitxml=reports/junit.xml         # тести + звіт
python -m build                             # wheel і sdist у dist/
gunicorn --bind 0.0.0.0:8000 app.main:app   # запуск
curl -f http://localhost:8000/health        # перевірка
```
