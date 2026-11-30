import tabs as tb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
test_data = ROOT / "datasets" / "test_data.csv"
null_data = ROOT / "datasets" / "null.csv"
dota_data = ROOT / "datasets" / "dota_data.csv"
mine_data = ROOT / "datasets" / "minecraft.csv"

table = tb.Table(["0", "1", "2", "3"], [
    [1, 0, 3, 4.7],
    [3, 2, -3, 3],
    [2, 1, 4, -0.2]
],
                 {"0": int, "1": int, "2": int, "3": float})

table.print_table()

table.add("1", "2")
table.print_table()

table.sub("2", "3", into="HAHAHA")
table.print_table()

table.mul("0", 44, into="0")
table.print_table()

table.div("1", [10, 2034, 0.03], into=None)
table.print_table()

print(table["1"])
table["1"] = ["Sova", "sing", "fofan"]
print(table["1"])
table.print_table()

