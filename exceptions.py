# wyjątki aplikacji

class SQLEditorError(Exception): # Bazowy wyjatek
    pass


class DatabaseNotSelectedError(SQLEditorError): # próbujemy wykonać operację bez wybranej bazy
    def __init__(self):
        super().__init__("Nie wybrano żadnej bazy danych. Użyj komendy 'open' lub 'new'")


class InvalidQueryError(SQLEditorError): # zapytanie SQL puste/niepoprawne
    def __init__(self, msg: str = "Zapytanie SQL jest niepoprawne lub puste"):
        super().__init__(msg)


class TableNotFoundError(SQLEditorError): # tabela nie istnieje w bazie
    def __init__(self, table_name: str):
        super().__init__(f"Tabela '{table_name}' nie istnieje w bazie danych")


class ExportError(SQLEditorError): # blad w exporcie
    def __init__(self, path: str, reason: str = ""):
        msg = f"Nie udało się wyeksportować do '{path}'"
        if reason:
            msg += f" Powód: {reason}"
        super().__init__(msg)
