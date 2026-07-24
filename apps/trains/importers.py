"""
Импорт расписания из CSV / XLSX.

Ожидаемые колонки:
  train_number, train_name, station_code, station_name,
  stop_order, arrival_time, departure_time, days_of_week

Пример строки:
  042А, Москва-СПб, MSK, Москва, 1, 2026-07-20 22:10, 2026-07-20 22:10, mon;wed;fri
"""
import csv
import io
from datetime import datetime

from openpyxl import load_workbook

from .models import Train, Station, RouteStop, WEEKDAY_KEYS


def _parse_days(raw: str) -> list[str]:
    parts = [p.strip().lower() for p in raw.replace(',', ';').split(';') if p.strip()]
    return [p for p in parts if p in WEEKDAY_KEYS]


def _parse_dt(raw: str):
    if not raw:
        return None
    raw = raw.strip()
    for fmt in ('%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%d.%m.%Y %H:%M'):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def _rows_from_csv(data: bytes) -> list[dict]:
    # Пробуем несколько кодировок
    encodings = ['utf-8-sig', 'utf-8', 'windows-1251', 'cp1251', 'koi8-r']
    text = None
    for enc in encodings:
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    
    if text is None:
        raise ValueError('Не удалось определить кодировку файла. Попробуйте сохранить CSV в UTF-8.')
    
    reader = csv.DictReader(io.StringIO(text))
    return [dict(r) for r in reader]

def _rows_from_xlsx(data: bytes) -> list[dict]:
    wb = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []
    headers = [str(h).strip() if h else '' for h in rows[0]]
    return [dict(zip(headers, r)) for r in rows[1:]]


def import_schedule(file) -> dict:
    name = file.name.lower()
    data = file.read()

    if name.endswith('.csv'):
        rows = _rows_from_csv(data)
    elif name.endswith('.xlsx'):
        rows = _rows_from_xlsx(data)
    else:
        raise ValueError('Поддерживаются только .csv и .xlsx')

    created_trains = 0
    created_stations = 0
    created_stops = 0
    errors: list[str] = []

    for idx, row in enumerate(rows, start=2):  # строка 2 = первая после заголовка
        try:
            train_number = str(row.get('train_number') or '').strip()
            train_name = str(row.get('train_name') or '').strip()
            station_code = str(row.get('station_code') or '').strip()
            station_name = str(row.get('station_name') or '').strip()
            stop_order = int(row.get('stop_order') or 0)
            arrival = _parse_dt(str(row.get('arrival_time') or ''))
            departure = _parse_dt(str(row.get('departure_time') or ''))
            days = _parse_days(str(row.get('days_of_week') or ''))

            if not (train_number and station_code and stop_order):
                errors.append(f'Строка {idx}: пропущены обязательные поля')
                continue

            train, t_created = Train.objects.get_or_create(
                number=train_number,
                defaults={'name': train_name},
            )
            if t_created:
                created_trains += 1

            station, s_created = Station.objects.get_or_create(
                code=station_code,
                defaults={'name': station_name or station_code},
            )
            if s_created:
                created_stations += 1

            RouteStop.objects.update_or_create(
                train=train,
                stop_order=stop_order,
                defaults={
                    'station': station,
                    'arrival_time': arrival,
                    'departure_time': departure,
                    'days_of_week': days,
                },
            )
            created_stops += 1

        except Exception as exc:  # noqa: BLE001
            errors.append(f'Строка {idx}: {exc}')

    return {
        'created_trains': created_trains,
        'created_stations': created_stations,
        'created_stops': created_stops,
        'errors': errors,
    }