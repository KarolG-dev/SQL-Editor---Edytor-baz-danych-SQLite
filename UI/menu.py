# Interface użytkownika


import sys
import os

from DataBase.manager import DatabaseManager
from Data_io.serializer import (
    export_to_json, export_to_csv, import_from_json,
    save_history_to_json, load_history_from_json, sanitize_filename
)
from UI.display import print_table, print_schema, print_history, header, separator
from exceptions import SQLEditorError

HISTORY_FILE = "query_history.json"


class MainMenu:


    def __init__(self):
        self.db = DatabaseManager()
        self.last_results: list[dict] = []
        # Wczytaj historię z poprzedniej sesji
        saved = load_history_from_json(HISTORY_FILE)
        self.db.query_history.extend(saved)

        self.supported_formats: set[str] = {"json", "csv"}

        # Słownik komend → metody

        self.commands: dict[str, callable] = {
            "help":    self._cmd_help,
            "new":     self._cmd_new,
            "open":    self._cmd_open,
            "close":   self._cmd_close,
            "tables":  self._cmd_tables,
            "schema":  self._cmd_schema,
            "run":     self._cmd_run,
            "export":  self._cmd_export,
            "import":  self._cmd_import,
            "history": self._cmd_history,
            "delete":  self._cmd_delete,
            "quit":    self._cmd_quit,
        }


    #  Pętla główna ---------------------------------------------------------------------

    def run(self) -> None:
        print("\n╔══════════════════════════════════════╗")
        print("║      SQL Editor  –  Python CLI       ║")
        print("╚══════════════════════════════════════╝")
        print("  Wpisz 'help' aby zobaczyć dostępne komendy\n")

        while True:
            db_label = f" [{os.path.basename(self.db.db_path)}]" if self.db.db_path else ""
            try:
                raw = input(f"sql{db_label}> ").strip()
            except (EOFError, KeyboardInterrupt):
                self._cmd_quit()

            if not raw:
                continue

            parts = raw.split(maxsplit=1)
            cmd = parts[0].lower()
            arg = parts[1] if len(parts) > 1 else ""

            try:
                if cmd in self.commands:
                    self.commands[cmd](arg)
                else:
                    print(f"  Nieznana komenda: '{cmd}'. Wpisz 'help'")
            except SQLEditorError as e:
                print(f"\n  [BŁĄD] {e}\n")
            except Exception as e:
                print(f"\n  [BŁĄD KRYTYCZNY] {e}\n")


    #  Komendy ------------------------------------------------------------------

    def _cmd_help(self, _: str = "") -> None:
        header("Dostępne komendy")
        cmds = [
            ("new <plik.db>",           "Tworzy nową bazę danych"),
            ("open <plik.db>",          "Otwiera istniejącą bazę"),
            ("close",                   "Zamyka bieżące połączenie"),
            ("tables",                  "Lista tabel w bazie"),
            ("schema [tabela]",         "Schemat bazy lub wybranej tabeli"),
            ("run <zapytanie SQL>",     "Wykonuje zapytanie SQL"),
            ("export <json/csv> <plik>",    "Eksportuje ostatni wynik do pliku"),
            ("import <plik.json>",      "Importuje dane z JSON"),
            ("history [n]",             "Wyświetla historię zapytań (opcjonalnie ostatnie n)"),
            ("delete history",          "Czyści historię zapytań (bez usuwania pliku)"),
            ("delete file <plik>",      "Usuwa podany plik z dysku"),
            ("quit",                    "Zapisuje historię i kończy program"),
        ]
        for cmd, desc in cmds:
            print(f"  {cmd:<30}  {desc}")
        separator()

    def _cmd_new(self, arg: str) -> None:
        path = arg.strip() or input("  Podaj nazwę pliku (np. moja.db): ").strip()
        if not path or not path.endswith(".db"):
            path = (path or "nowa") + ".db"
        self.db.open(path)

    def _cmd_open(self, arg: str) -> None:
        path = arg.strip() or input("  Podaj ścieżkę do pliku .db: ").strip()
        self.db.open(path)

    def _cmd_close(self, _: str = "") -> None:
        self.db.close()

    def _cmd_tables(self, _: str = "") -> None:
        tables = self.db.get_tables()
        header("Tabele w bazie")
        if tables:
            for t in tables:
                print(f"  • {t}")
        else:
            print("  (brak tabel)")

    def _cmd_schema(self, arg: str) -> None:
        header("Schemat bazy")
        if arg.strip():
            info = self.db.get_table_info(arg.strip())
            print_schema({arg.strip(): info})
        else:
            print_schema(self.db.get_schema())

    def _cmd_run(self, arg: str) -> None:
        sql = arg.strip()
        if not sql:
            print("  Podaj zapytanie SQL po komendzie 'run'")
            return
        header("Wynik zapytania")
        results = self.db.execute_query(sql)
        self.last_results = results
        print_table(results)

    def _cmd_export(self, arg: str) -> None:
        parts = arg.split(maxsplit=1)
        if len(parts) < 2:
            print(f"  Użycie: export <format> <plik>  (formaty: {', '.join(self.supported_formats)})")
            return
        fmt, path = parts[0].lower(), parts[1]
        safe_path = sanitize_filename(path)

        if fmt not in self.supported_formats:
            print(f"  Nieznany format '{fmt}'. Obsługiwane: {', '.join(self.supported_formats)}")
            return
        if not self.last_results:
            print("  Brak wyników do eksportu. Najpierw wykonaj zapytanie komendą 'run'")
            return

        if fmt == "json":
            export_to_json(self.last_results, safe_path)
        elif fmt == "csv":
            export_to_csv(self.last_results, safe_path)

    def _cmd_import(self, arg: str) -> None:
        path = arg.strip()
        if not path:
            print("  Użycie: import <plik.json>")
            return
        data = import_from_json(path)
        self.last_results = data
        print_table(data)

    def _cmd_history(self, arg: str) -> None:
        header("Historia zapytań")
        n = int(arg.strip()) if arg.strip().isdigit() else None
        print_history(self.db.history_generator(n))

    def _cmd_delete(self, arg: str) -> None:
        parts = arg.strip().split(maxsplit=1)
        subcmd = parts[0].lower() if parts else ""

        if subcmd == "history":  # Czyści historie w pamięci nie usuwajac pliku
            self.db.query_history.clear()
            print("  Historia zapytań została wyczyszczona")

        elif subcmd == "file":
            if len(parts) < 2:
                print("  Użycie: delete file <nazwa_pliku>")
                return
            path = parts[1].strip()
            if not os.path.exists(path):
                print(f"  Plik '{path}' nie istnieje")
                return
            confirm = input(f"  Czy na pewno chcesz usunąć '{path}'? (tak/nie): ").strip().lower()
            if confirm == "tak":
                os.remove(path)
                print(f"------PLIK '{path}' ZOSTAŁ USUNIĘTY------")
            else:
                print("-------ANULOWANO USUWANIE--------")

        else:
            print("  Użycie:")
            print("    delete history       – czyści historię zapytań")
            print("    delete file <plik>   – usuwa plik z dysku")

    def _cmd_quit(self, _: str = "") -> None:
        save_history_to_json(self.db.query_history, HISTORY_FILE)
        print("\n  --------Historia zapisana----------\n")
        print("\n  --------PROGRAM ZAKOŃCZONY---------")
        sys.exit(0)