import tabs as tb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
test_data = ROOT / "datasets" / "test_data.csv"
null_data = ROOT / "datasets" / "null.csv"
dota_data = ROOT / "datasets" / "dota_data.csv"
path = ROOT / "datasets" / "minecraft.csv"

table = tb.load_csv(path)

# 1. GET
assert len(table) == 20
assert table.get_values() == [row[0] for row in table.data]
assert table.get_column_types()[3] is int
assert table.get_column_types(False)["blocks_mined"] is int

row = table.get_rows_by_number(1, copy_table=True)
assert row.get_value() == table.get_values()[1]

index = table.get_values()[0]
assert table.get_rows_by_index(index).data[0] == table.data[0]

# 2. SET VALUE
original = table.data

row.set_value(500, "blocks_mined")

assert row.get_value("blocks_mined") == 500
assert table.data == original

# 3. SET VALUES
table.set_values([500] * len(table), "blocks_mined")
assert table.get_values("blocks_mined") == [500] * len(table)

# 4. SET COLUMN TYPES
table.set_column_types({"blocks_mined": float}, by_number=False)

assert table.types["blocks_mined"] is float
assert all(type(v) is float for v in table.get_values("blocks_mined"))

# 5. ПРОВЕРКА НЕУДАЧНОГО ПРЕОБРАЗОВАНИЯ
original = table.data
original_types = table.types

try:
    table.set_column_types(
        {"session_status": int},
        by_number=False
    )
except (ValueError, TypeError):
    pass
else:
    raise AssertionError("Ожидалась ошибка преобразования!")

assert table.data == original
assert table.types == original_types

print("Все основные проверки Table пройдены!")

table = tb.Table(
    columns=['a', 'b'],
    data=[[2, 2], [4, 5], [6, 3]],
    types={'a': int, 'b': int},
)

assert table.eq('a', table, 'b') == [True, False, False]
assert table.ne('a', table, 'b') == [False, True, True]
assert table.gr('a', table, 'b') == [False, False, True]
assert table.ge('a', table, 'b') == [True, False, True]
assert table.ls('a', table, 'b') == [False, True, False]
assert table.le('a', table, 'b') == [True, True, False]

mask = table.ge('a', table, 'b')
assert table.filter_rows(mask).data == [[2, 2], [6, 3]]

short_table = tb.Table(columns=['b'], data=[[2]], types={'b': int})
try:
    table.eq('a', short_table, 'b')
except ValueError as error:
    assert str(error) == 'Длины должны быть равны!'
else:
    raise AssertionError('Сравнение столбцов разной длины должно вызвать ValueError')

try:
    table.filter_rows([True, False])
except ValueError:
    pass
else:
    raise AssertionError('Маска неверной длины должна вызвать ValueError')

try:
    table.filter_rows([True, 1, False])
except TypeError:
    pass
else:
    raise AssertionError('Небулевский элемент маски должен вызвать TypeError')

empty = table.filter_rows([False, False, False])
assert len(empty) == 0
assert empty.columns == table.columns
assert empty.types == table.types

view = table.filter_rows([True, False, False])
copied = table.filter_rows([True, False, False], copy_table=True)

copied.set_value(7, 'a')
assert copied.get_value('a') == 7
assert table.get_values('a') == [2, 4, 6]

view.set_value(8, 'a')
assert view.get_value('a') == 8
assert table.get_values('a') == [8, 4, 6]
assert copied.get_value('a') == 7

print('Все проверки сравнений прошли')
table['a'] = [False, 10.2, 10]
table.add("a", 3)
print(table['a'])
table.print_table()