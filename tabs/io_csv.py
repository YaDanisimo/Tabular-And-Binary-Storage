from .table import Table
from .autotype import autotype
from pathlib import Path
import csv


def _get_table_data(path, headers, delimiter, encoding, newline):
    """Прсер таблицы из .csv файла"""

    """
    headers: list | tuple - массиов заголовков становится headers
    headers = True - берётся первая строка файла как заголовки
    headers = None - создаётся массив заголовков из индексов
    """

    # берём и проверяем путь к файлу
    path = Path(path)
    
    if not path.is_file():
        raise FileNotFoundError(f"Файл не найден: {path}")

    with open(path, mode='r', encoding=encoding, newline=newline) as file:
        rows = list(csv.reader(file, delimiter=delimiter))

    # если csv пустой -> пустая таблица
    if not rows:
        return None, []

    n_cols = len(rows[0])

    # парсинг и генерация заголовков
    if isinstance(headers, (list, tuple)):
        if len(headers) != n_cols:
            raise ValueError(
                f"{path}: длина header ({len(headers)}) "
                f"не совпадает с числом столбцов в файле ({n_cols})"
            )

        if not all(isinstance(name, str) for name in headers):
            raise TypeError(
                f"{path}: все имена столбцов в headers должны быть str"
            )

        column_names = list(headers)
        data_rows = rows

    elif headers is True:
        column_names = list(rows[0])
        data_rows = rows[1:]

    elif headers is None:
        column_names = [str(name) for name in range(n_cols)]
        data_rows = rows

    else:
        raise ValueError(
            f"header должен быть только True, None или list/tuple[str]\n"
            f"получено {type(headers)}"
        )

    # служит для нумерации строк файла при ошибке
    offset = 2 if headers is True else 1

    # переводим строки в двумерный массив
    data = []
    for idx, row in enumerate(data_rows, start=offset):
        if len(row) != n_cols:
            raise ValueError(
                f"{path}, строка {idx}: {len(row)} полей вместо {n_cols}"
            )

        data.append([value if value != "" else None for value in row])

    return column_names, data


def load_table(*paths, headers=True, autotyping: bool = True, encoding: str ="utf-8", delimiter: str =",", newline: str = ""):
    """Загружает и объединяет файлы в единую таблицу"""

    if not paths:
        raise ValueError("Не передан ни один путь к файлу")


    if len(delimiter) != 1:
        raise ValueError(f"delimiter должен быть одним символом, получено {delimiter}")

    common_columns = None
    all_data = []

    # обработка каждого файла
    for path in paths:
        # парсим данные из фпайла
        columns, data = _get_table_data(
            path, headers=headers, delimiter=delimiter,
            encoding=encoding, newline=newline,
        )

        # проверка единой структурые таблиц
        if columns is None:
            raise ValueError(f"Файл пуст: {path}")

        if common_columns is None:
            common_columns = columns

        elif columns != common_columns:
            raise ValueError(
                f"Структура столбцов в {path} не совпадает с первым файлом:\n"
                f"    ожидалось: {common_columns}\n"
                f"    получено:  {columns}"
            )

        # распаковываем строки таблицы в общий массив
        all_data.extend(data)

    if not all_data:
        raise ValueError(
            f"Таблица пуста (0 строк данных). Файлы: {paths}"
        )
    # создание таблицы
    table = Table(common_columns, all_data)

    # авто определение типа кажой колонки и перевод её значений в определённый тип
    if autotyping:
        autotype(table)

    return table


def _save_csv(rows, path, encoding, headers, delimiter, newline):
    """Сохраняет строки c заголовками в указанный .csv"""
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, mode="w", encoding=encoding, newline=newline) as file:
        writer = csv.writer(file, delimiter=delimiter)

        if headers is not None:
            writer.writerow(headers)
        writer.writerows(rows)


def save_table(table: Table, name: str = "test", path: Path | str ="saved_test_files/", max_rows=None,
               save_headers=True, delimiter: str = ",", encoding="utf-8", newline=""):
    """Делит таблицу на равное количество и сохраняет по разным файлам"""
    
    if not isinstance(table, Table):
        raise TypeError(f"Ожидалась Table, получено {type(table)}")

    if len(delimiter) != 1:
        raise ValueError(f"delimiter должен быть одним символом, получено {delimiter}")

    # берём данные таблицы
    headers = table.columns if save_headers else None
    _, data, _ = table.unzip

    # сохраняем путь к файлу для записи
    base = Path(path) / name

    # запись в один файл
    if max_rows is None:
        current_path = base.with_suffix(".csv")
        _save_csv(data, current_path, encoding, headers, delimiter, newline)

    # запись в несколько файлов
    elif isinstance(max_rows, int) and not isinstance(max_rows, bool) and max_rows > 0:
        # границы чанка для записи в текущий файл
        left_border = 0
        right_border = max_rows
        data_size = len(data)

        # постфикс в названии файла
        file_prefix = 1
        while left_border < data_size:
            chunked_rows = data[left_border:right_border]

            # Сохранение к текущий чанк таблица
            current_path = base.with_name(f"{base.name}_{file_prefix}.csv")
            _save_csv(chunked_rows, current_path, encoding, headers, delimiter, newline)

            # переход к следующему чанку
            left_border += max_rows
            right_border = min(right_border + max_rows, data_size)
            file_prefix += 1

    else:
        raise ValueError(f"max_rows должен быть положительным int или None, получено {max_rows}")
