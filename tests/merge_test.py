import tabs as tb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
test_data = ROOT / "datasets" / "test_data.csv"
null_data = ROOT / "datasets" / "null.csv"
dota_data = ROOT / "datasets" / "dota_data.csv"
mine_data = ROOT / "datasets" / "minecraft.csv"

table = tb.load_csv(test_data)
table.print_table()

tb.save_pickle(table, "merge_test", "pickle_file_tests/", 25)
table1 = tb.load_pickle("pickle_file_tests/merge_test_0.pkl")
table2 = tb.load_pickle("pickle_file_tests/merge_test_1.pkl")

table = tb.merge_tables(table1, table2)
table.print_table()


part1_data = ROOT / "datasets" / "merge_part_1.csv"
part2_data = ROOT / "datasets" / "merge_part_2.csv"

part1 = tb.load_csv(part1_data)
part2 = tb.load_csv(part2_data)

table = tb.merge_tables(part1, part2)
table.print_table()

table = tb.merge_tables(part1, part2, by_number=False)
print(table)
table.print_table()