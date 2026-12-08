from pathlib import Path
from collections import defaultdict
import csv
from rdkit import Chem
from ase.db import connect
from ase.io import read
from ase.data import covalent_radii

ROOT = Path("..")
DB = ROOT / "molecules.db"  # 文件夹 0/ 对应数据库行 id=1


def get_bonds(atoms):
    z = atoms.numbers
    d = atoms.get_all_distances(mic=False)
    return {(i, j) for i in range(len(z)) for j in range(i + 1, len(z))
            if d[i, j] < 1.25 * (covalent_radii[z[i]] + covalent_radii[z[j]])}


def same_connectivity(atoms, smiles):
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    expected_z = [a.GetAtomicNum() for a in mol.GetAtoms()]
    expected_bonds = {tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx())))
                      for b in mol.GetBonds()}
    return (list(atoms.numbers) == expected_z
            and get_bonds(atoms) == expected_bonds)


def get_energy(atoms):
    try:
        return atoms.get_potential_energy()  # eV
    except (RuntimeError, ValueError, AttributeError):
        return None


groups = defaultdict(list)
with connect(str(DB)) as db:
    for folder in sorted((p for p in ROOT.iterdir()
                          if p.is_dir() and p.name.isdigit()),
                         key=lambda p: int(p.name)):
        trajectory = folder / "optimized.traj"
        if not trajectory.exists():
            continue
        smiles = db.get(id=int(folder.name) + 1).smiles
        # 跳过不存在或为空的轨迹文件
        if not trajectory.is_file() or trajectory.stat().st_size == 0:
            print(f"跳过 {folder}：轨迹文件不存在或为空")
            continue

        # 跳过损坏或无法读取的轨迹文件
        try:
            first = read(trajectory, index=0)
            last = read(trajectory, index=-1)
        except Exception as e:
            print(f"跳过 {folder}：{e}")
            continue
        groups[smiles].append((folder.name, same_connectivity(last, smiles),
                               get_energy(first), get_energy(last)))

rows = []
for smiles, items in groups.items():
    unchanged = [item for item in items if item[1]]
    candidates = unchanged if unchanged else items
    energy_index = 3 if unchanged else 2
    candidates = [item for item in candidates if item[energy_index] is not None]
    if not candidates:
        print(smiles, "缺少能量，跳过")
        continue
    best = min(candidates, key=lambda item: item[energy_index])
    kept = ",".join(item[0] for item in unchanged)
    frame = "last" if unchanged else "first"
    print(f"{smiles}: 连接未变 [{kept}]，选 {best[0]}/ 的 {frame} 帧 "
          f"({best[energy_index]:.8f} eV)")
    rows.append((smiles, kept, best[0], frame, best[energy_index]))

with open("../selected_structures.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["smiles", "unchanged_folders", "selected_folder",
                     "frame", "energy_eV"])
    writer.writerows(rows)
