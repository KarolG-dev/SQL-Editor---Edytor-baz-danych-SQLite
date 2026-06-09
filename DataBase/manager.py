# Głowna logika SQL Editor

import sqlite3
import re

from exceptions import InvalidQueryError, TableNotFoundError
from decorators import require_db, log_execution_time


class DatabaseManager: # Klasa zarządzająca połączeniem i operacjami na bazie SQLite


    def __init__(self):
        self.connection: sqlite3.Connection | None = None
        self.db_path: str | None = None
        self.query_history: list[str] = []


    #  Połączenie ----------------------------------------------------------------------------

    def open(self, path: str) -> None: # Otwiera lub tworzy plik bazy danych SQLite
        if self.connection:
            self.connection.close()
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.db_path = path
        print(f"  Otwarto bazę: {path}")

    def close(self) -> None: # Zamyka bieżące połączenie z bazą
        if self.connection:
            self.connection.close()
            self.connection = None
            self.db_path = None
            print("  Połączenie z bazą zostało zamknięte.")


    #  Wykonywanie zapytań ----------------------------------------------------------------------------

    @require_db
    @log_execution_time
    def execute_query(self, sql: str) -> list[dict]: # Wykonuje zapytanie SQL i zwraca wyniki jako listę słowników
        if not sql.strip():
            raise InvalidQueryError()

        self.query_history.append(sql.strip())

        try:
            cursor = self.connection.execute(sql)
            self.connection.commit()

            if cursor.description:
                return [dict(row) for row in cursor.fetchall()]
            return []
        except sqlite3.Error as e:
            self.connection.rollback()
            raise InvalidQueryError(str(e)) from e


    #  Informacje o strukturze bazy ----------------------------------------------------------

    @require_db
    def get_tables(self) -> list[str]: # Zwraca listę tabel w bieżącej bazie
        cursor = self.connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
        )
        return [row[0] for row in cursor.fetchall()]

    @require_db
    def get_table_info(self, table_name: str) -> list[dict]: # Zwraca informacje o kolumnach danej tabeli
        tables = self.get_tables()
        if table_name not in tables:
            raise TableNotFoundError(table_name)
        cursor = self.connection.execute(f"PRAGMA table_info({table_name});")
        return [dict(row) for row in cursor.fetchall()]

    @require_db
    def get_schema(self) -> dict[str, list[dict]]: # Zwraca pełny schemat bazy jako słownik {tabela: [kolumny]}
        return {table: self.get_table_info(table) for table in self.get_tables()}


    #  Generator historii zapytań -------------------------------------------------------------------

    def history_generator(self, last_n: int | None = None): # Generator zwracający kolejne zapytania z historii
        history = self.query_history if last_n is None else self.query_history[-last_n:]
        for i, query in enumerate(history, start=1):
            yield i, query
