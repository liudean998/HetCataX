"""Extract an active center from ASE Atoms for HETCatAX r_relax_sim."""

from numbers import Integral

import ase
import math
import networkx as nx
import numpy as np
from ase import Atoms
from scipy.signal import find_peaks
from sklearn.neighbors import KernelDensity
from typing import List

radii = [0.32, 0.28, 1.23, 0.89, 0.82, 0.77, 0.75, 0.73, 0.71, 0.58, 1.54, 1.36, 1.18, 1.18, 1.10, 1.02,
         0.99, 1.06, 2.03, 1.74, 1.44, 1.32, 1.22, 1.18, 1.17, 1.17, 1.16, 1.15, 1.17, 1.25, 1.26, 1.22,
         1.22, 1.17, 1.14, 1.16, 2.16, 1.91, 1.62, 1.45, 1.34, 1.30, 1.27, 1.25, 1.25, 1.28, 1.34, 1.48,
         1.44, 1.41, 1.43, 1.35, 1.33, 1.40, 2.35, 1.98, 1.69, 1.65, 1.64, 1.64, 1.63, 1.82, 1.85, 1.62,
         1.61, 1.60, 1.58, 1.58, 1.58, 1.70, 1.58, 1.44, 1.34, 1.30, 1.28, 1.26, 1.27, 1.30, 1.37, 1.44,
         1.48, 1.54, 1.52, 1.46, 1.45, 1.50, 2.60, 2.21, 2.15, 2.06, 2.00, 1.96, 1.90, 1.87, 1.80, 1.69]


def get_bond_range(atom_systems: List[ase.Atoms]) -> dict:
    """
    获取原子体系各种键长的成键范围
    :param atom_systems:
    :return:
    """
    l2_lsts: List[np.ndarray] = [item.get_all_distances(mic=True)
                                 for item in atom_systems]  # 三个体系的二体距离矩阵
    upper_triangle_indices = [np.triu_indices_from(i, k=1) for i in l2_lsts]  # 二体距离矩阵的上三角索引
    atomic_lsts = [item.get_atomic_numbers() for item in atom_systems]  # 三个体系的原子序数列表
    bond_hist = {}
    bond_range = {}
    for l2, upper_tri_idx, atomic_lst in zip(l2_lsts, upper_triangle_indices, atomic_lsts):
        for i, j in zip(*upper_tri_idx):
            atom_i = atomic_lst[i]
            atom_j = atomic_lst[j]
            bond_ = sorted([atom_i, atom_j])
            bond_ = [str(i) for i in bond_]
            bond_name = "-".join(bond_)
            dis_ij_max = (radii[atom_j - 1] + radii[atom_i - 1]) * 1.2
            if 0 < l2[i, j] < dis_ij_max and bond_name not in bond_hist.keys():
                bond_hist[bond_name] = []
        # 统计所有的距离在(0,4)内的所有二体关系
        for i, j in zip(*upper_tri_idx):
            if 4 > l2[i, j] > 0:
                bond_ = sorted([atomic_lst[i], atomic_lst[j]])
                bond_ = [str(i) for i in bond_]
                bond_name = "-".join(bond_)
                if bond_name in bond_hist.keys():
                    bond_hist[bond_name].append(l2[i, j])
    # 高斯核密度对分布进行拟合，寻找峰值和双峰之间的谷值，计算成键距离的范围
    for key, value in bond_hist.items():
        if value:
            kde = KernelDensity(kernel='gaussian', bandwidth=0.08)
            kde.fit(np.array(value).reshape(-1, 1))
            m = np.linspace(0, 4, 4000)
            n = np.exp(kde.score_samples(m.reshape(-1, 1)))
            dy_dx_forward = np.gradient(n, m, edge_order=1)
            dy_dx_zero = [i for i in range(len(dy_dx_forward)) if math.isclose(dy_dx_forward[i], 0, abs_tol=0.01)]
            peaks = sorted(find_peaks(n)[0])
            if len(peaks) == 0:
                continue
            elif len(peaks) == 1:
                upper_bound_lst = [i for i in dy_dx_zero if i > peaks[0] + 10]
                upper_bound_lst.append(3999)
                upper_bound = min(upper_bound_lst)
                bond_range[key] = (2 * m[peaks[0]] - m[upper_bound], m[upper_bound])
            else:
                # 考虑到一个化学键的长度可能是多峰分布，通过聚类的方式将最有可能是成键的峰位置划为同一簇
                min_peaks_cluse = [peaks[0]]
                for x in peaks[1:]:
                    for y in min_peaks_cluse:
                        if 0.83 * x <= y <= 1.2 * x:
                            min_peaks_cluse.append(x)
                            break
                min_peaks_mean = int(np.mean(min_peaks_cluse))
                if len(min_peaks_cluse) == len(peaks):
                    upper_bound_lst = [i for i in dy_dx_zero if i > peaks[-1] + 10]
                    upper_bound_lst.append(3999)
                    upper_bound = min(upper_bound_lst)
                    bond_range[key] = (2 * m[min_peaks_mean] - m[upper_bound], m[upper_bound])
                else:
                    start, end = peaks[len(min_peaks_cluse) - 1], peaks[len(min_peaks_cluse)]
                    upper_bound_lst = [i for i in range(start + 10, end - 10, 1) if
                                       math.isclose(dy_dx_forward[i], 0, abs_tol=0.01)]
                    upper_bound_lst.extend(
                        [i for i in range(start + 1, end - 2, 1) if dy_dx_forward[i] * dy_dx_forward[i + 1] < 0])
                    upper_bound_lst = list(set(upper_bound_lst))
                    upper_bound = min(upper_bound_lst)
                    bond_range[key] = (2 * m[min_peaks_mean] - m[upper_bound], m[upper_bound])
    return bond_range


def extract_active_center(atoms: Atoms) -> Atoms:
    """Select tag-2 adsorbates, nearby catalyst atoms, and one bond hop."""
    tags = atoms.get_tags()
    adsorbate = np.flatnonzero(tags == 2)
    catalyst = np.flatnonzero(tags != 2)
    if not adsorbate.size or not catalyst.size:
        raise ValueError("Expected both tag-2 adsorbate atoms and catalyst atoms.")

    numbers = atoms.get_atomic_numbers()
    if np.any((numbers < 1) | (numbers > len(radii))):
        raise ValueError("An atomic number is outside the original radii table.")

    distances = atoms.get_all_distances(mic=True)
    nearby = catalyst[np.any(distances[np.ix_(adsorbate, catalyst)] <= 3.5, axis=0)]
    if not nearby.size:
        raise ValueError("No catalyst atom is within 3.5 Å of the adsorbate.")

    bond_ranges = get_bond_range([atoms])
    graph = nx.Graph()
    graph.add_nodes_from(range(len(atoms)))
    for i, j in zip(*np.triu_indices(len(atoms), k=1)):
        a, b = sorted((numbers[i], numbers[j]))
        limits = bond_ranges.get(f"{a}-{b}")
        if limits is not None and limits[0] <= distances[i, j] <= limits[1]:
            graph.add_edge(i, j)

    indices = set(adsorbate)
    indices.update(nearby)
    for index in nearby:
        indices.update(graph.neighbors(index))
    return atoms[sorted(indices)]


def build_similarity_payload(atoms: Atoms, number: int = 100) -> dict:
    """Return a JSON-serializable POST body for /api/self_g/r_relax_sim/."""
    if isinstance(number, bool) or not isinstance(number, Integral) or number < 1:
        raise ValueError("number must be a positive integer.")
    center = extract_active_center(atoms)
    return {
        "as_stru": {
            "cell": center.cell.array.tolist(),
            "positions": center.get_positions().tolist(),
            "atomic_numbers": center.get_atomic_numbers().tolist(),
            "number": int(number),
        },
        "model_type": "system",
    }

