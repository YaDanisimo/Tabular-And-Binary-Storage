from copy import deepcopy
from .autotype import _cast_column, _cast_value
import operator

class Table:
    """
    _columns - список столбцов
    _data - список строк
    _types - словарь {столбец: тип}
    """

    def __init__(self, columns: list[str], data: list[list], types: dict = None): # нужен ли types
        self._columns = list(columns)
        self._data = list(data)

        if types is None:
            self._types = {col: str for col in self._columns}
        else:
            self._types = dict(types)

    """ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ"""

    def _resolve_column(self, column: int | str):
        if isinstance(column, int): # случай с индексом
            if column < len(self._columns):
                return self._columns[column]

            raise IndexError(f"индекс {column} выходи за пределы диапазона")

        if isinstance(column, str): # случай с названием столбца
            if column in self._columns:
                return column

            raise ValueError(f"Столбца {column} не существует")

        raise TypeError(f"Недопустимый тип: {type(column).__name__}")


    def _column_index(self, column):
        """Возвращает индекс столбца по имени или индексу апхахппх"""
        name = self._resolve_column(column)
        return self._columns.index(name)


    """ДЛЯ ОТЛАДКИ / ФИЧИ"""

    @property
    def columns(self):
        return list(self._columns)

    @property
    def types(self):
        return dict(self._types) # так создаётся копия

    @property
    def data(self):
        return deepcopy(self._data)

    @property
    def unzip(self): # не создаёт копии
        return self._columns, self._data, self._types

    def __len__(self):
        return len(self._data)


    """ДЛЯ ПОЛУЧЕНИЯ ДАННЫХ""" # get функции


    def get_value(self, column=0):

        if len(self._data) != 1:
            raise ValueError('Ожидалась одна строка!')

        value =  self.get_values(column)

        return value[0]

    def get_values(self, column=0):
        column = self._column_index(column)
        values = []

        for row in self._data:
            values.append(row[column])

        return values

    def get_rows_by_number(self, start, stop=None, copy_table=False):
        if stop is None:
            stop = start + 1

        selected = self._data[start:stop]

        if copy_table:
            selected = deepcopy(selected)

        return Table(self._columns, selected, types=self.types)


    def get_rows_by_index(self, *values, copy_table=False):
        index_column = 0
        rows = []

        for row in self._data:
            if row[index_column] in values:
                rows.append(row)

        if copy_table:
            rows = deepcopy(rows)

        if len(rows) == 0:
            raise ValueError("Пустая таблица!")

        return Table(self._columns, rows, self._types)

    def get_column_types(self, by_number=True):
        if not by_number:
            return self.types

        types = {}

        for column_name, type_ in self.types.items():
            column = self._column_index(column_name)
            types[column] = type_

        return types

    """ДЛЯ ИЗМЕНЕНИЯ ДАННЫХ""" # set функции


    def set_value(self, value, column=0):  # Изменяет значение согласно ожидаемому и изменяет _data
        if len(self._data) != 1:
            raise ValueError('Ожидалась одна строка!')

        column = self._column_index(column)
        expected_type = self._types[self._columns[column]]

        if value is not None and type(value) is not expected_type:
            value = _cast_value(value, type(value), expected_type)

        self._data[0][column] = value

    def set_values(self, values, column=0): # преобразуем новые значения под ожидаемый тип столбца
        column = self._column_index(column)
        expected_type = self._types[self._columns[column]]
        converted_values = []

        if len(values) != len(self._data):
            raise ValueError('Количество новых значений не равно количеству строк!')

        for value in values:
            if type(value) is not expected_type and value is not None:
                value = _cast_value(value, type(value), expected_type)
            converted_values.append(value)

        for new_value, old_row in zip(converted_values, self._data):
            old_row[column] = new_value

    def set_column_types(self, types_dict, by_number=True): # выполняет преобразование на глубокой копии, а затем заменяет данные и обновляет _types только у той таблицы, на которой его вызвали
        data = deepcopy(self._data)
        types = deepcopy(self._types)

        for column, new_type in types_dict.items():
            TypeErrors = False
            if by_number and type(column) is not int:
                TypeErrors = True
            elif not by_number and type(column) is not str:
                TypeErrors = True
            if TypeErrors:
                raise TypeError('Некорректный тип ключа!')

            column_index = self._column_index(column)

            column_name = self._columns[column_index]
            cur_type = self._types[column_name]

            _cast_column(data, column_index, cur_type, new_type)
            types[column_name] = new_type

        self._data = data
        self._types = types

    """ОБРАЩЕНИЕ К СТОЛБЦУ""" # обращения типа table[column] = values

    def __getitem__(self, column: int | str):
        index = self._column_index(self._resolve_column(column))
        return  [row[index] for row in self._data] # список значений столбца (копия)

    def __setitem__(self, column: int | str, values: list | tuple):
        self.set_values(column=column, values=values)

    # def __delitem__(self, index):
    #     del self.items[index]


    """АРИФМЕТИЧЕСКИЕ ОПЕРАЦИИ"""

    _OPS = {
        "+": lambda x, y: x + y,
        "-": lambda x, y: x - y,
        "*": lambda x, y: x * y,
        "/": lambda x, y: x / y if y != 0 else "error"
    }

    def _resolve_operand(self, operand):
        """
        Возвращает (список значений, тип операнда).
        Допустимые операнды:
          - str значения столбца
          - int/float/bool (скаляр)
          - list/tuple
        """
        if isinstance(operand, str):
            col_name = self._resolve_column(operand)
            return self.get_values(col_name), self._types[col_name]

        if isinstance(operand, int) and not isinstance(operand, bool):
            col_name = self._resolve_column(operand)
            return self.get_values(col_name), self._types[col_name]

        if isinstance(operand, (int, float, bool)):
            return [operand] * len(self._data), type(operand)

        if isinstance(operand, (list, tuple)):
            if len(operand) != len(self._data):
                raise ValueError(
                    f"Длина списка операндов ({len(operand)}) не равна "
                    f"числу строк ({len(self._data)})"
                )
            return list(operand), self._infer_list_type(operand)

        raise TypeError(
            f"Недопустимый тип операнда: {type(operand).__name__}. "
            f"Ожидалось: str, int, float, bool, list, tuple"
        )

    def _infer_list_type(self, values: list | tuple):
        """Определяет тип списка значений по его ненулевым элементам."""
        list_types = set()
        for val in values:
            if val is None:
                continue
            val_type = type(val)
            if val_type not in (int, float, bool):
                raise TypeError(
                    f"Список содержит недопустимый тип: {val_type.__name__}. "
                    f"Разрешены: int, float, bool"
                )
            list_types.add(val_type)
        if not list_types:
            return int
        if float in list_types:
            return float
        if int in list_types:
            return int
        return bool

    def _result_type(self, op: str, type1, type2):
        """
        Определяет тип результата операции по типам операндов.
        Правила:

        """
        allowed = {int, float, bool}
        if type1 not in allowed or type2 not in allowed:
            raise TypeError(
                f"Операция {op} не поддерживается для типов "
                f"{type1.__name__} и {type2.__name__}"
            )

        if op == "/":
            return float
        if type1 is float or type2 is float:
            return float
        if type1 is int or type2 is int:
            return int

        return int
    """ПОДДЕРЖКА ОПЕРАЦИЙ СРАВНЕНИЯ"""

    def filter_rows(self, bool_list, copy_table=False):

        selected = []
        if not all(isinstance(keep, bool) for keep in bool_list):
            raise TypeError('Маска должна быть из булевских значений!')

        if len(bool_list) != len(self._data):
            raise ValueError('Длины должны быть равны!')

        for row, keep in zip(self._data, bool_list):
            if keep is True:
                selected.append(row)

        if copy_table:
            selected = deepcopy(selected)

        return Table(self._columns, selected, types=self.types)

    def _compare(self, column1, table2, column2, operation):

        values1 = self.get_values(column1)
        values2 = table2.get_values(column2)
        bool_list = []

        if len(values1) != len(values2):
            raise ValueError('Длины должны быть равны!')

        for value1, value2 in zip(values1, values2):
            bool_list.append(operation(value1, value2))

        return bool_list

    def eq(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.eq)

    def gr(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.gt)

    def ls(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.lt)

    def ge(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.ge)

    def le(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.le)

    def ne(self, column1, table2, column2):
        return self._compare(column1, table2, column2, operator.ne)

    def _apply_none(self, op: str, a, b):
        """Для +, - как 0, для *, / как 1"""
        if a is None and b is None:
            return None

        neutral = 0 if op in ("+", "-") else 1
        na = neutral if a is None else a
        nb = neutral if b is None else b
        return self._OPS[op](na, nb)

    def _generate_result_name(self, left_name: str, op: str, right_name: str) -> str:
        """Генерирует уникальное имя для результирующего столбца."""
        ops = {"+": "add", "-": "sub", "*": "mul", "/": "div"}
        base = f"({left_name}_{ops[op]}_{right_name})"
        name = base
        i = 1
        while name in self._columns:
            name = f"{base}_{i}"
            i += 1
        return name

    def _store_column(self, name: str, values: list | tuple, type_):
        """
        Записывает значения в столбец.
        Если столбец существует - перезаписывает и обновляет тип.
        Если нет - создаёт новый.
        """
        if name in self._columns:
            idx = self._columns.index(name)
            for row, val in zip(self._data, values):
                row[idx] = val
            self._types[name] = type_
        else:
            self._columns.append(name)
            for row, val in zip(self._data, values):
                row.append(val)
            self._types[name] = type_

    def _operand_name(self, op_val):
        if isinstance(op_val, str):
            return self._resolve_column(op_val)
        if isinstance(op_val, int) and not isinstance(op_val, bool):
            return self._resolve_column(op_val)
        return str(op_val)

    def _binary_op(self, op: str, left, right, into=None):
        left_name = self._operand_name(left)
        right_name = self._operand_name(right)

        left_vals, l_type = self._resolve_operand(left)
        right_vals, r_type = self._resolve_operand(right)

        if l_type not in (int, float, bool):
            raise TypeError(
                f"Столбец '{left_name}' имеет тип {l_type.__name__}, "
                f"не поддерживающий арифметические операции"
            )
        if r_type not in (int, float, bool):
            raise TypeError(
                f"Операнд имеет тип {r_type.__name__}, "
                f"не поддерживающий арифметические операции"
            )

        res_type = self._result_type(op, l_type, r_type)

        result_vals = []
        for i, (a, b) in enumerate(zip(left_vals, right_vals)):

            if a is None or b is None:
                val = self._apply_none(op, a, b)
            else:
                val = self._OPS[op](a, b)
                if val == "error":
                    raise ZeroDivisionError(
                    f"Деление на ноль в строке {i}."
                    f"(операнды: {x} {/} {y})"
                ),

            result_vals.append(val)

        if into is None:
            into = self._generate_result_name(left_name, op, right_name)
        elif not isinstance(into, str):
            raise TypeError(
                f"Параметр 'into' должен быть str, получено {type(into).__name__}"
            )

        self._store_column(into, result_vals, res_type)
        return self

    def add(self, left, right, into=None):
        return self._binary_op("+", left, right, into)

    def sub(self, left, right, into=None):
        return self._binary_op("-", left, right, into)

    def mul(self, left, right, into=None):
        return self._binary_op("*", left, right, into)

    def div(self, left, right, into=None):
        return self._binary_op("/", left, right, into)

    """ВЫВОД ТАБЛИЦЫ"""


    def print_table(self):
        columns = self._columns  # list
        n_rows = len(self._data)  # list[list]
        n_cols = len(columns)

        if not columns:
            print("Таблица не содержит столбцов.")
            return

        headers = [str(col) for col in columns]

        # _data — список списков, поэтому приводим значения по индексу
        rows = [
            [str(value) for value in row]
            for row in self._data
        ]

        # проверка "числовости" столбца по индексу i
        numeric = [
            n_rows > 0 and all(
                isinstance(row[i], (int, float))
                and not isinstance(row[i], bool)
                for row in self._data
            )
            for i in range(n_cols)
        ]

        widths = []
        for i, header in enumerate(headers):
            width = len(header)
            for row in rows:
                width = max(width, len(row[i]))
            widths.append(width)

        index_width = max(1, len(str(n_rows - 1)))
        sep = "  "

        header_line = sep.join(
            header.rjust(width) if is_numeric else header.ljust(width)
            for header, width, is_numeric in zip(headers, widths, numeric)
        )

        print(" " * index_width + sep + header_line.rstrip())

        for i, row in enumerate(rows):
            formatted_row = sep.join(
                value.rjust(width) if is_numeric else value.ljust(width)
                for value, width, is_numeric in zip(row, widths, numeric)
            )
            print(str(i).rjust(index_width) + sep + formatted_row.rstrip())

    def __repr__(self):
        return f"Table(columns={self._columns}, rows={len(self._data)})"

