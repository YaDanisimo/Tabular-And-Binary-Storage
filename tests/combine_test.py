from tabs import Table
from tabs.combine import concat, split


def expect_value_error(operation, *args):
    try:
        operation(*args)
    except ValueError:
        return
    raise AssertionError(f'{operation.__name__} должна вызвать ValueError')


columns = ['a', 'b']
types = {'a': int, 'b': int}
table1 = Table(columns, [[2, 2], [4, 5]], types)
table2 = Table(columns, [[3, 6]], types)

combined = concat(table1, table2)
assert combined.data == [[2, 2], [4, 5], [3, 6]]
assert combined.columns == columns
assert combined.types == types

expect_value_error(concat, table1, Table(['b', 'a'], [[6, 3]], types))
expect_value_error(concat, table1, Table(columns, [[3.0, 6]], {'a': float, 'b': int}))

left, right = split(combined, 2)
assert left.data == table1.data
assert right.data == table2.data
assert concat(left, right).data == combined.data

empty, full = split(combined, 0)
assert empty.data == []
assert empty.columns == columns
assert empty.types == types
assert full.data == combined.data

expect_value_error(split, combined, -1)
expect_value_error(split, combined, len(combined) + 1)

full, empty = split(combined, len(combined))
assert full.data == combined.data
assert empty.data == []
assert empty.columns == columns
assert empty.types == types

print('Все проверки concat и split прошли')
