from tabs import Table

def concat(table1, table2):

    if not table1.columns == table2.columns:
        raise ValueError('Столбцы должны совпадать!')

    if not table1.types == table2.types:
        raise ValueError('Типы столбцов должны совпадать!')

    new_rows = table1.data + table2.data

    return Table(table1.columns, new_rows, types=table1.types)

def split(table, row_number):

    rows = table.data
    left = rows[:row_number]
    right = rows[row_number:]

    if not 0 <= row_number <= len(table):
        raise ValueError('Граница разделения некорректна!')

    return Table(table.columns, left, types=table.types), Table(table.columns, right, types=table.types)
