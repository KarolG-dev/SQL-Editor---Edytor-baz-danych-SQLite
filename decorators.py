# Dekoratory aplikacji


import functools
import time

from exceptions import DatabaseNotSelectedError


def require_db(method): # sprawda czy baza jest otwarta jesli nie DatabaseNotSelectedError()
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        if not hasattr(self, "connection") or self.connection is None:
            raise DatabaseNotSelectedError()
        return method(self, *args, **kwargs)
    return wrapper

# dekorator mierzący czas każdego zapytania i podajacy wynik
def log_execution_time(method):
    @functools.wraps(method)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = method(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  [czas wykonania: {elapsed:.4f}s]")
        return result
    return wrapper
