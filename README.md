# Расписание поездов

Локальный монолит: Django 5 + PostgreSQL 15.

## Быстрый старт

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Создать БД в PostgreSQL 15:
# CREATE DATABASE train_schedule_db;

python manage.py migrate
python manage.py createsuperuser --role admin
python manage.py runserver

Открой http://127.0.0.1:8000/


---

## 2. Пакет `config/`

### `config/__init__.py`

```python