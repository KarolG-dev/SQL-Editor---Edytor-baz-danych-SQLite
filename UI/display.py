# Wyświetlanie wyników w terminalu



def print_table(rows: list[dict]) -> None: # Wyświetla listę słowników jako sformatowaną tabelę w terminalu
    if not rows:
        print("    (brak wyników)")
        return

    headers = list(rows[0].keys())
    col_widths = {h: max(len(h), max(len(str(row.get(h, ""))) for row in rows)) for h in headers}

    sep = "+-" + "-+-".join("-" * col_widths[h] for h in headers) + "-+"
    header_row = "| " + " | ".join(h.ljust(col_widths[h]) for h in headers) + " |"

    print(sep)
    print(header_row)
    print(sep)
    for row in rows:
        line = "| " + " | ".join(str(row.get(h, "")).ljust(col_widths[h]) for h in headers) + " |"
        print(line)
    print(sep)
    print(f"  {len(rows)} rekord(ów)")


def print_schema(schema: dict[str, list[dict]]) -> None: # Wyświetla schemat bazy danych
    if not schema:
        print("  (baza nie zawiera żadnych tabel)")
        return
    for table, columns in schema.items():
        print(f"\n  Tabela: {table}")
        for col in columns:
            nullable = "" if col["notnull"] else " [NULL]"
            pk = " [PK]" if col["pk"] else ""
            default = f" DEFAULT {col['dflt_value']}" if col["dflt_value"] else ""
            print(f"    - {col['name']}  {col['type']}{pk}{nullable}{default}")


def print_history(generator) -> None: # Wyświetla historię zapytań korzystając z przekazanego generatora
    found = False
    for i, query in generator:
        found = True
        print(f"  {i:>3}. {query}")
    if not found:
        print("  (historia jest pusta)")


def separator(char: str = "─", width: int = 60) -> None: # drukuje separator pozimy
    print(char * width)


def header(title: str) -> None: # Drukuje naglowek
    separator()
    print(f"  {title.upper()}")
    separator()
