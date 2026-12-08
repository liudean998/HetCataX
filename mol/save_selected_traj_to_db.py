from pathlib import Path
from ase.db import connect
from ase.io import read

ROOT = Path("/home/hfwang/runvaspjob/liud/mol/OC20/is2ib#/normal/workdir/vaspdir")
OUTPUT_DB = Path("/home/hfwang/runvaspjob/liud/mol/OC20/is2ib#/normal/deal/selected_structures.db")

FOLDERS = """0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 
39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 
78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100 101 102 103 104 105 106 107 108 109 110 111 112 
113 114 115 116 117 118 119 120 121 122 123 124 125 126 127 128 129 130 131 132 133 134 135
"""
FIRST = {21, 22, 36, 49, 56, 79, 82, 86, 101, 103, 107, 108, 116, 122, 132}

# 可选：从原数据库保留 SMILES 和原始分子 ID。
SOURCE_DB = Path("/home/hfwang/runvaspjob/liud/mol/autohtc/molecules-new.db")
source_rows = []
if SOURCE_DB.is_file():
    with connect(str(SOURCE_DB)) as db:
        source_rows = list(db.select())

if OUTPUT_DB.exists():
    OUTPUT_DB.unlink()

count = 0
with connect(str(OUTPUT_DB)) as db:
    for number in map(int, FOLDERS.split()):
        frame = "first" if number in FIRST else "last"
        traj = ROOT / str(number) / "optimized.traj"
        if not traj.is_file() or traj.stat().st_size == 0:
            print(f"跳过 {number}：没有轨迹或文件为空")
            continue
        try:
            atoms = read(str(traj), index=0 if frame == "first" else -1)
            kvp = {"folder_id": number, "selected_frame": frame}
            # 文件夹编号 0 对应原始数据库第一条记录
            if number < len(source_rows):
                for key in ("smiles", "source_id"):
                    if key in source_rows[number].key_value_pairs:
                        kvp[key] = source_rows[number].key_value_pairs[key]
            db.write(atoms, key_value_pairs=kvp)
            count += 1
        except Exception as exc:
            print(f"跳过 {number}：{exc}")

print(f"成功保存 {count}/136 个结构到 {OUTPUT_DB}")
