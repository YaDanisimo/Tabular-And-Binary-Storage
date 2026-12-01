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


def merge_tables(table1: Table, table2: Table, by_number: bool =True, how: str = "inner") -> Table:
    columns = table1.columns + table2.columns
    types = table1.types + table2.types

    if how == "inner":
        row_count = min(len(table1.data), len(table2.data))
    elif how == "outer":
        row_count = max(len(table1.data), len(table2.data))
    else:
        raise ValueError(f"способ {how} не определён. Ожидалось: inner, outer.")

    # coming soon