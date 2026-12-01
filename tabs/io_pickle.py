from .table import Table
from .combine import split, concat
import pickle
from pathlib import Path


def _import_table(path):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {path}")

    with open(path, mode='rb') as file:
        table = pickle.load(file)

    return table


def load_table(*paths):

    if not paths:
        raise ValueError("Не передан ни один путь к файлу")

    table = None
    for path in paths:
        sub_table = _import_table(path)
        if table is None:
            table = sub_table
        else:
            table = concat(table, sub_table)

    return table

def _save_pickle(path, table):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, mode='wb') as file:
        pickle.dump(table, file)


def save_table(table: Table, name: str, path: Path | str, max_rows=None):
    if path[-4:] == ".pkl":
        path = path[:-4]

    base = Path(path) / name

    if max_rows is None:
        path = base.with_suffix(".pkl")
        _save_pickle(path, table)

    elif isinstance(max_rows, int) and max_rows > 0:
        file_prefix = 0
        while max_rows < len(table):
            sub_table, table = split(table, max_rows)
            current_path = base.with_name(f"{base.name}_{file_prefix}.pkl")
            _save_pickle(current_path, sub_table)

            file_prefix += 1

        current_path = base.with_name(f"{base.name}_{file_prefix}.pkl")
        _save_pickle(current_path, table)

    else:
        raise ValueError(f"max_rows должен быть положительным int или None, получено {max_rows}")
