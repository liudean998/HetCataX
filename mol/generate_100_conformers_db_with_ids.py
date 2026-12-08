#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每个 SMILES 用 RDKit ETKDG 生成 100 个未优化初始构象。
每个构象存入 ASE molecules.db，将原始 SMILES 和 source_id 写入 KVP。
不进行 UFF、DFT 或任何能量筛选。

依赖: pip install rdkit ase numpy
运行: python generate_100_conformers_db.py
"""

from pathlib import Path

from ase import Atoms
from ase.db import connect
from rdkit import Chem
from rdkit.Chem import AllChem

# SMILES -> 原始分子 ID。ASE 的 id 是数据库行号，所以 KVP 使用 source_id。
# SMILES_LIST = [
#     r"[O]C=CO",  # CHOHCHO | id=123886
# ]

SMILES_DICT = {
    "[C-]#[O+]": 123841,  # id=123841
    "[CH]=C=O": 123842,  # id=123842
    "CC=O": 123843,  # id=123843
    "C[CH2]": 123844,  # id=123844
    "[CH2]": 123845,  # id=123845
    "[NH]": 123846,  # id=123846
    "ON=O": 123847,  # id=123847
    "[O][N+](=O)[O-]": 123848,  # id=123848
    "O=C[C]O": 123849,  # CHOCOH | id=123849
    "[NH]N=O": 123850,  # id=123850
    "C=C": 123851,  # id=123851
    "[CH]=[CH]O": 123852,  # CHCHCOH | id=123852
    "C#C": 123853,  # id=123853
    "CN=NO": 123854,  # CH3NNOH | id=123854
    "[N+](=O)[O-]": 123855,  # id=123855
    "[CH2]=[C]O": 123856,  # CH2COH [CH2]=[C][OH] | id=123856
    "[CH]O": 123857,  # CHOH | id=123857
    "CN=[N]": 123858,  # id=123858
    "[CH]": 123859,  # id=123859
    "CC[O]": 123860,  # id=123860
    "N=O": 123861,  # id=123861
    "[C]=[CH]O": 123862,  # CCHOH | id=123862
    "[C][CH]=O": 123863,  # CCHO | id=123863
    "C[C]=O": 123864,  # id=123864
    "[CH]=O": 123865,  # id=123865
    "[C]O": 123866,  # COH | id=123866
    "OC#CO": 123867,  # COHCOH | id=123867
    "O=C=C[O]": 123868,  # id=123868
    "OC[C]O": 123869,  # CH2OHCOH | id=123869
    "CN(C)N=O": 123870,  # id=123870
    "C[C]O": 123871,  # CH3COH | id=123871
    "[CH2][CH]=O": 123872,  # CH2CHO | id=123872
    "N#N": 123873,  # id=123873
    "OC=CO": 123874,  # CHOHCHOH | id=123874
    "[CH2]CO": 123875,  # CH2CH2OH | id=123875
    "[C]=C=O": 123876,  # id=123876
    "[O]C[C]=O": 123877,  # OCH2CO | id=123877
    "C[C]": 123878,  # CH3C | id=123878
    "[C]CO": 123879,  # CCH2OH | id=123879
    "[CH][CH]=O": 123880,  # CHCHO | id=123880
    "[NH2]": 123881,  # id=123881
    "C[O]": 123882,  # id=123882
    "C=CO": 123883,  # CH2CHOH | id=123883
    "OCC=O": 123884,  # CH2OHCHO | id=123884
    "O[CH]=[C]O": 123885,  # CHOHCOH | id=123885
    r"[O]/C=C\O": 123886,  # CHOHCHO | id=123886
    "[N]": 123887,  # id=123887
    "[NH]=[N]": 123888,  # id=123888
    "C=[CH]": 123889,  # id=123889
    "O=[N+]([O-])N=O": 123890,  # O2NNO | id=123890
    "C=O": 123891,  # id=123891
    "O=CC=O": 123892,  # OCHCHO H和O在同一侧 | id=123892
    "[CH2]=[C]": 123893,  # CH2C | id=123893
    "OC[C]=O": 123894,  # CH2OHCO | id=123894
    "OC[CH]O": 123895,  # CH2OHCHOH | id=123895
    "[CH3]": 123896,  # id=123896
    "[O]C[CH]O": 123897,  # OCH2CHOH | id=123897
    "[CH2]O": 123898,  # CH2OH | id=123898
    "[OH]": 123899,  # id=123899
    "[H]": 123900,  # id=123900
    "C#CO": 123901,  # CHCOH | id=123901
    "[C]#[C]": 123902,  # id=123902
    "[O]": 123903,  # id=123903
    "[C]#N": 123904,  # id=123904
    "C=C=O": 123905,  # id=123905
    "[CH]CO": 123906,  # CHCH2OH | id=123906
    "[H]N=N[H]": 123907,  # NHNH  H在同侧 | id=123907
    "[C]#C": 123908,  # id=123908
    "[N]=O": 123909,  # id=123909
    "NN=O": 123910,  # id=123910
    "C[CH]O": 123911,  # CH3CHOH | id=123911
    "N#[N+][O-]": 123912,  # id=123912
    "C": 123913,  # id=123913
    "CO": 123914,  # id=123914
    "CCO": 123915,  # id=123915
    "O": 123916,  # id=123916
    "[C]": 123917,  # id=123917
    "CN(C)N": 123918,  # (CH3)2NNH2 | id=123918
    "NN": 123919,  # NH2NH2 H2在同侧 | id=123919
    "[O-][N+](=O)[N+](=O)[O-]": 123920,  # id=123920
    "N": 123921,  # id=123921
    "NO": 123922,  # id=123922
    "CO[C]": 123923,  # CH3OC | id=123923
    "COC[O]": 123924,  # CH3OCH2O | id=123924
    "[CH2]O[C]O": 123925,  # CH2OCOH | id=123925
    "CO[CH]": 123926,  # CH3OCH | id=123926
    "OCO[C]": 123927,  # CH2OHOC | id=123927
    "[O]C[O]": 123928,  # OCH2O | id=123928
    "[CH2]O[CH]O": 123929,  # CH2OCHOH | id=123929
    "C[CH](O)[O]": 123930,  # CH3CHOOH | id=123930
    "O=C=O": 123931,  # id=123931
    "C[CH]": 123932,  # CH3CH | id=123932
    "[O]C[C]O": 123933,  # OCH2COH | id=123933
    "CC(=O)O": 123934,  # id=123934
    "[CH2]C(=O)O": 123935,  # CH2COOH | id=123935
    "[CH]C(=O)O": 123936,  # CHCOOH | id=123936
    "[CH](O)O[CH]": 123937,  # CHOCHOH | id=123937
    "[CH2]O[C]=O": 123938,  # CH2OCO | id=123938
    "[CH2]O[CH]": 123939,  # CH2OCH | id=123939
    "O=C=C=O": 123940,  # id=123940
    "CC([O])[O]": 123941,  # CH3CHOO | id=123941
    "[CH2]C[O]": 123942,  # CH2CH2O | id=123942
    "CO[C]O": 123943,  # CH3OCOH | id=123943
    "[O]CO[CH]": 123944,  # CHOCH2O | id=123944
    "[O][C]O[CH]": 123945,  # CHOCO | id=123945
    "OCO[CH]": 123946,  # OHCH2OCH | id=123946
    "[O]O": 123947,  # id=123947
    "[CH2]OC[O]": 123948,  # CH2OCH2O | id=123948
    "[CH]C(=O)[O]": 123949,  # CHCO2 | id=123949
    "OC=C=O": 123950,  # CHOHCO | id=123950
    "O=CO[CH]": 123951,  # OCHOCH | id=123951
    "[O][CH](O)[CH]": 123952,  # CHCHOOH | id=123952
    "CO[CH2]": 123953,  # CH3OCH2 | id=123953
    "[CH2]OCO": 123954,  # CH2OCH2OH | id=123954
    "[O][C](O)[C]": 123955,  # CCOOH | id=123955
    "[CH2]OC=O": 123956,  # CH3CO2 | id=123956
    "[O]CC[O]": 123957,  # OCH2CH2O | id=123957
    "CO[C]=O": 123958,  # CH3OCO | id=123958
    "[CH2][CH]([O])[O]": 123959,  # CH2CHO2 | id=123959
    "O=[C]O": 123960,  # OCOH | id=123960
    "O=C[O]": 123961,  # id=123961
    "[O]CCO": 123962,  # OCH2CH2OH | id=123962
    "[C]OC=O": 123963,  # COCHO | id=123963
    "CC(=O)[O]": 123964,  # id=123964
    "[O]CO": 123965,  # OCH2OH | id=123965
    "O=C=[C]O": 123966,  # OCCOH | id=123966
    "[CH2]O[CH2]": 123967,  # CH2OCH2 | id=123967
    "[O][CH](O)[CH2]": 123968,  # CH2CHOOH | id=123968
    "COC=O": 123969,  # CH3OCHO | id=123969
    "[CH]C[O]": 123970,  # CHCH2O | id=123970
    "O=CO": 123971,  # id=123971
    "CO[CH]O": 123972,  # CH3OCHOH | id=123972
    "[CH2]C(=O)[O]": 123973,  # CH2CO2 | id=123973
    "[O][O]": 123974,  # id=123974
    "[O]CC=O": 123975,  # OCH2CHO | id=123975
    "[H][H]": 123976,  # id=123976
}

# SMILES_DICT = {
#     "CC([O])[O]": 123941,  # CH3CHOO | id=123941
# }

NUM_CONFS = 50
CELL = (10.0, 11.0, 12.0)  # Å，与原脚本一致
PBC = True                 # 与原脚本一致；气相非周期计算可改为 False
OUTPUT_DB = "molecules-new.db"


def main():
    # 每次运行重新生成数据库，避免把旧结果重复追加。
    output = Path(OUTPUT_DB)
    if output.exists():
        output.unlink()

    total = 0
    with connect(str(output)) as db:
        for i, (smiles, source_id) in enumerate(SMILES_DICT.items(), start=1):
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                raise ValueError(f"无效 SMILES: {smiles}")
            mol = Chem.AddHs(mol)

            params = AllChem.ETKDGv3()
            params.randomSeed = 42 + i
            params.pruneRmsThresh = -1.0  # 不去重，保留相似构象
            params.numThreads = 0

            conf_ids = AllChem.EmbedMultipleConfs(
                mol, numConfs=NUM_CONFS, params=params
            )
            symbols = [atom.GetSymbol() for atom in mol.GetAtoms()]

            for conf_id in conf_ids:
                positions = mol.GetConformer(int(conf_id)).GetPositions()
                atoms = Atoms(
                    symbols=symbols,
                    positions=positions,
                    cell=CELL,
                    pbc=PBC,
                )
                atoms.center()

                # 原始 SMILES 和原始 ID 均存入 KVP；ASE 的 id 保留给数据库行号。
                db.write(atoms, key_value_pairs={"smiles": smiles, "source_id": source_id})
                total += 1

            print(f"{i}: ID={source_id}, {smiles}, 生成 {len(conf_ids)} 个初始构象")

    print(f"已保存 {total} 个结构到 {output.resolve()}")


if __name__ == "__main__":
    main()
