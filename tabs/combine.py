from tabs import Table

def concat(table1: Table, table2: Table) -> Table:

    if not table1.columns == table2.columns:
        raise ValueError('Столбцы должны совпадать!')

    if not table1.types == table2.types:
        raise ValueError('Типы столбцов должны совпадать!')

    new_rows = table1.data + table2.data

    return Table(table1.columns, new_rows, types=table1.types)


def split(table: Table, row_number: int) -> (Table, Table):

    rows = table.data
    left = rows[:row_number]
    right = rows[row_number:]

    if not 0 <= row_number <= len(table):
        raise ValueError('Граница разделения некорректна!')

    return Table(table.columns, left, types=table.types), Table(table.columns, right, types=table.types)


def merge_tables(table1: Table, table2: Table, by_number: bool = True, how: str = "inner") -> Table:
    if how not in ("inner", "outer"):
        raise ValueError(f"Недопустимое значение how='{how}'. Ожидается 'inner' или 'outer")
    # объединяем названия столбцов
    columns1 = table1.columns
    columns2 = table2.columns

    key_col_name = None
    if not by_number:
        if columns1[0] != columns2[0]:
            raise ValueError("Не совпадают названия столбцов с ключами в таблицах.")
        key_col_name = columns1[0]
        columns1 = columns1[1:]
        columns2 = columns2[1:]

    common_columns = set(columns1) & set(columns2)
    new_columns1 = [f"{col}_1" if col in common_columns else col for col in columns1]
    new_columns2 = [f"{col}_2" if col in common_columns else col for col in columns2]

    result_columns = []
    if key_col_name:
        result_columns += [key_col_name]

    result_columns += new_columns1 + new_columns2

    # объединяем привязку столбцов к типам
    table1_types = table1.types
    table2_types = table2.types

    result_types = {}

    if key_col_name:
        result_types[key_col_name] = result_columns[0]

    for old_col, new_col in zip(columns1, new_columns1):
        result_types[new_col] = table1_types[old_col]

    for old_col, new_col in zip(columns2, new_columns2):
        result_types[new_col] = table2_types[old_col]

    # объединяем строки
    l_data, r_data = table1.data, table2.data
    result_data = []
    if by_number:
        len_rows1 = len(columns1)
        len_rows2 = len(columns2)

        if how == "inner":
            row_count = min(len(l_data), len(r_data))

        else: # how == "outer"
            len_diff = len(l_data) - len(r_data)
            if len_diff >= 0:
                row_count = len(l_data)
                for i in range(len_diff):
                    r_data.append([None] * len_rows2)
            else:
                row_count = len(r_data)
                for j in range(len_diff):
                    l_data.append([None] * len_rows1)

        for i in range(row_count):
            result_data.append(l_data[i] + r_data[i])
    else:
        dict1 = {}
        for row in l_data:
            key = row[0]
            if key in dict1:
                raise ValueError(f"Обнаружен дубликат ключа '{key}'")
            dict1[key] = row[1:]

        dict2 = {}
        for row in r_data:
            key = row[0]
            if key in dict2:
                raise ValueError(f"Обнаружен дубликат ключа '{key}'")
            dict2[key] = row[1:]

        if how == "inner":
            keys = set(dict1) & set(dict2)
        else: # how == "outer"
            keys = set(dict1) | set(dict2)

        # пустые строки при случае не совпадения длин таблиц
        none_row1 = [None] * len(columns1)
        none_row2 = [None] * len(columns2)

        for key in keys:
            values1 = dict1.get(key, none_row1)
            values2 = dict2.get(key, none_row2)
            result_data.append([key] + values1 + values2)

    return Table(result_columns, result_data, result_types)

