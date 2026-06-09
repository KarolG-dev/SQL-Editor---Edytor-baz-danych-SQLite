# Eksport import

import json
import csv
import re
from pathlib import Path

from exceptions import ExportError

# lambda użyta do serjalizcji nazwy pliku
sanitize_filename = lambda name: re.sub(r"[^\w\-.]", "_", name)


def export_to_json(data: list[dict], path: str) -> None: # Eksportuje dane do pliku JSON
    try:
        safe_path = Path(path)
        with open(safe_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  Wyeksportowano {len(data)} rekordów do: {safe_path}")
    except OSError as e:
        raise ExportError(path, str(e)) from e


def export_to_csv(data: list[dict], path: str) -> None: # Eksportuje dane do pliku CSV
    if not data:
        print("  Brak danych do eksportu.")
        return
    try:
        safe_path = Path(path)
        with open(safe_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
        print(f"  Wyeksportowano {len(data)} rekordów do: {safe_path}")
    except OSError as e:
        raise ExportError(path, str(e)) from e


def import_from_json(path: str) -> list[dict]: # Importuje dane z pliku JSON i zwraca listę rekordów
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"  Wczytano {len(data)} rekordów z: {path}")
        return data
    except (OSError, json.JSONDecodeError) as e:
        raise ExportError(path, str(e)) from e


def load_history_from_json(path: str) -> list[str]: # Wczytuje historię zapytań z pliku JSON
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return []


def save_history_to_json(history: list[str], path: str) -> None: # Zapisuje historię zapytań do pliku JSON
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except OSError as e:
        raise ExportError(path, str(e)) from e
