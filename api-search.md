# 数据库检索 API

## 快速开始

1. 访问 [hetcatax.com](https://hetcatax.com)，在网站的「教程」中复制个人 API 密钥。
2. 将密钥粘贴到请求头 `Authorization` 的值处。下方 Python 示例中的对应位置是 `粘贴你的 API 密钥`。
3. 选择要查询的模块，填入完整 API 地址和对应的 JSON 请求参数，发送 `POST` 请求。

| 查询模块 | 接口路径 |
| --- | --- |
| 体系（System）、分子（Molecule）、催化剂（Catalyst） | `/api/self_g/r_relax/` |
| 反应（Reaction） | `/api/self_g/r_react/` |
| 活性中心结构相似性 | `/api/self_g/r_relax_sim/` |

填写完整 URL 时，将教程提供的 API 服务地址与上表的接口路径拼接。详细参数见文末的[体系、分子与催化剂请求参数](#体系分子与催化剂请求参数)、[反应请求参数](#反应请求参数)和[活性中心相似性请求参数](#活性中心相似性请求参数)，响应结构见[返回字段](#返回字段)。

### Python 调用示例

先运行 `pip install requests`，再将下方任一接口的 JSON 请求示例保存为 `request.json`，按需修改筛选条件。

```python
import json
import requests

api_url = "填入完整 API 地址"
headers = {"Authorization": "粘贴你的 API 密钥"}

with open("request.json", encoding="utf-8") as file:
    payload = json.load(file)

response = requests.post(api_url, headers=headers, json=payload, timeout=30)
response.raise_for_status()
data = response.json()["data"]
```

## 体系、分子与催化剂检索

`POST /api/self_g/r_relax/`

完整字段、类型和取值见文末的[体系、分子与催化剂请求参数](#体系分子与催化剂请求参数)。

| 参数 | 用途 |
| --- | --- |
| `model_type` | 模块类型，可填 `system`、`molecule` 或 `catalyst` |
| `base` | 按元素、化学式或 ID 查询。按元素查询时，`model: 1` 对应 Only，`model: 0` 对应 At Least。化学式用元素计数对象，如 `{"C": 2, "H": 4}` |
| `graph` | 结构图筛选，包含节点、节点属性及边 |
| `abstract` | 原子数范围、数据来源和弛豫类型 |
| `symmetry`、`topo` | 晶体对称性和拓扑 ID |
| `params` | 计算参数，如 `encut`、`ismear` |
| `page`、`size` | 页码和每页条数，`size` 默认为 15 |

### 请求示例

查询含 C 且原子数为 100 的体系。

```json
{
  "base": {"model":0,"element":["C"],"formula":{},"id":-1000},
  "graph": {"atom_list":[],"atom_tag":[],"bond_list":[]},
  "abstract": {"num_of_atoms":[100,100],"source":"","relax_type":0},
  "symmetry": {"spa_gro":-1000,"cry_sys":"","miller_index":[]},
  "topo": {"mol_mid":-1000,"cata_mid":-1000,"as_mid":-1000},
  "params": {"prec":"","encut":-1000,"nelect":-1000,"ismear":-1000,"sigma":-1000,"ispin":-1000,"nupdown":-1000,"lhfcalc":"","hfscreen":-1000,"algo":"","gga":"","ldipol":"","idipol":-1000,"efield":-1000,"ibrion":-1000,"isif":-1000,"isym":-1000,"ldau":"","idvw":-1000,"lsol":"","lreal":""},
  "size": 10,
  "model_type": "system"
}
```

## 反应检索

`POST /api/self_g/r_react/`

完整字段、类型和取值见文末的[反应请求参数](#反应请求参数)。

| 参数 | 用途 |
| --- | --- |
| `is`、`ts`、`fs` | 初态、过渡态和终态筛选，使用相同的对象数组结构 |
| `cata` | 按催化剂元素或拓扑 ID 筛选 |
| `abstract` | 反应物与产物数量、能垒及反应焓范围，范围按最小值、最大值填写 |
| `symmetry`、`params` | 晶体对称性和计算参数 |
| `page`、`size` | 页码和每页条数，`size` 默认为 15 |

状态筛选可选用 `element`、`formula`、`stru` 或 `topo`。按元素筛选时，`model` 可填 `at_least` 或 `only`。按结构筛选时，`stru` 包含 `atom_list` 和 `bond_list`。

### 请求示例

查询初态含 C、催化剂含 Cu 的反应，并设置能垒和反应焓范围。

```json
{
  "is": [{"element":["C"],"model":"at_least","stru":{},"topo":-1000}],
  "ts": [],
  "fs": [],
  "cata": {"element":["Cu"],"model":"at_least","topo":{}},
  "abstract": {"reactant_num":[0,5],"product_num":[],"barrier":[0,8],"enthalpy":[-10,10]},
  "symmetry": {"cry_sys":"","spa_gro":-1000,"miller_index":[]},
  "params": {"prec":"","encut":350,"nelect":-1000,"ismear":-1000,"sigma":-1000,"ispin":-1000,"nupdown":-1000,"lhfcalc":"","hfscreen":-1000,"algo":"","gga":"","ldipol":-1000,"efield":-1000,"ibrion":-1000,"isif":-1000,"isym":-1000,"ldau":"","idvw":-1000,"lsol":"","lreal":""}
}
```

## 活性中心结构相似性检索

`POST /api/self_g/r_relax_sim/`

提交待比较的活性中心结构，获取数据库中的相似记录及其相似度。请求体包含晶胞、原子坐标和原子序数。完整字段见文末的[活性中心相似性请求参数](#活性中心相似性请求参数)。

### 从 ASE Atoms 生成请求参数

使用独立脚本 [active_center.py]([api-search(1).md](..%2F..%2Fxwechat_files%2Fwxid_ypofhjs5zzzj52_6e8e%2Fmsg%2Ffile%2F2026-12%2Fapi-search%281%29.md)./active_center.py) 预处理包含催化剂和吸附质的 ASE `Atoms` 对象。将吸附质原子的标签设为 `2`，并为周期结构保留正确的晶胞和周期边界设置。脚本按最小镜像距离选取距吸附质 3.5 Å 内的催化剂原子，再加入其一阶成键邻居和吸附质，生成相似性检索所需的结构。

安装依赖：`pip install ase numpy scipy scikit-learn networkx`。将脚本放在调用代码所在目录。

```python
import json

from active_center import build_similarity_payload

# atoms 是已标注吸附质的 ASE Atoms 对象
payload = build_similarity_payload(atoms, number=100)
with open("request.json", "w", encoding="utf-8") as file:
    json.dump(payload, file)
```

生成的 `request.json` 可直接用于上方的 Python 调用示例。也可以调用 `extract_active_center(atoms)` 单独获取提取出的 ASE `Atoms` 结构。

### 请求示例

下例仅展示 JSON 结构。实际检索时，请用待查询结构的完整数据替换晶胞、坐标和原子序数。

```json
{
  "as_stru": {
    "cell": [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 15.0]],
    "positions": [[5.0, 5.0, 5.0], [5.0, 5.0, 6.8]],
    "atomic_numbers": [29, 8],
    "number": 100
  },
  "model_type": "system"
}
```

## 读取结果

完整响应结构见文末的[返回字段](#返回字段)。

| 字段或状态 | 含义 |
| --- | --- |
| `code` | 业务状态码，`200` 表示成功 |
| `data.infos` | 当前页的结果列表 |
| `data.count` | 体系、分子、催化剂及反应检索中满足筛选条件的记录总数 |
| HTTP `401` | 鉴权失败，请检查 `Authorization` 请求头中的密钥 |

## 字段参考

各接口均通过请求头 `Authorization`（字符串，必填）传入个人 API 密钥。以下请求字段均位于 JSON 请求体中。字段名前的对象名表示其所在层级，例如 `base.element`。

### 体系、分子与催化剂请求参数

| 字段 | 类型与含义 |
| --- | --- |
| `model_type` | 字符串，`system`、`molecule` 或 `catalyst` |
| `page`、`size` | 整数，页码和每页条数，`size` 默认 15 |
| `base.model` | 整数，Only 为 1，其余模式为 0，默认 0 |
| `base.element` | 字符串数组，Only 或 At Least 模式的元素列表 |
| `base.formula` | 对象，Formula 模式的元素计数，如 `{"C":2,"H":4}` |
| `base.id` | 整数，ID 模式下查询的记录 ID |
| `graph.atom_list` | 字符串数组，节点列表 |
| `graph.atom_tag`、`graph.bond_list` | 整数数组，节点属性和边列表 |
| `abstract.num_of_atoms` | 整数数组，按最小值、最大值填写原子数范围 |
| `abstract.source` | 字符串，数据来源 |
| `abstract.relax_type` | 弛豫类型，原说明列出 slab 和 bulk，原请求示例传入整数 `0` |
| `symmetry.spa_gro`、`symmetry.cry_sys`、`symmetry.miller_index` | 空间群编号（整数）、晶系（字符串）、米勒指数（原参数表为字符串，原示例为数组） |
| `topo.mol_mid`、`topo.cata_mid`、`topo.as_mid` | 整数，分子、催化剂和活性位点的拓扑 ID |

元素、化学式和 ID 按所选模式填写。原参数表把 `symmetry` 下的三个字段和 `params` 下列明的字段标为可选。其余字段按对应模式及请求体结构参考上方示例。

#### 计算参数 `params`

| 类型 | 字段 |
| --- | --- |
| 字符串 | `prec`、`lhfcalc`、`algo`、`gga`、`ldipol`、`ldau`、`lsol`、`lreal` |
| 整数 | `encut`、`nelect`、`ismear`、`idipol`、`ivdw` |
| 数值 | `sigma`、`nupdown`、`hfscreen`、`efield` |
| 原请求示例中的其他字段 | `ispin`、`ibrion`、`isif`、`isym`、`idvw`，示例均传入整数 `-1000` |

### 反应请求参数

| 字段 | 类型与含义 |
| --- | --- |
| `page`、`size` | 整数，页码和每页条数，`size` 默认 15 |
| `is`、`ts`、`fs` | 对象数组，分别筛选初态、过渡态、终态，使用下表的状态字段 |
| `cata.element`、`cata.model`、`cata.topo` | 催化剂元素列表（字符串数组）、元素匹配方式（字符串）、拓扑 ID（整数）。原请求示例以 `{}` 填写未指定的 `cata.topo` |
| `abstract.reactant_num`、`abstract.product_num` | 整数数组，反应物与产物数量范围 |
| `abstract.barrier`、`abstract.enthalpy` | 两元素数值数组，分别为能垒与反应焓的最小值和最大值，默认均为 `[-100,100]` |
| `symmetry.cry_sys`、`symmetry.spa_gro`、`symmetry.miller_index` | 晶系（字符串）、空间群编号（整数）、米勒指数（字符串数组） |

#### 状态字段 `is[]`、`ts[]`、`fs[]`

| 字段 | 类型与含义 |
| --- | --- |
| `element` | 字符串数组，元素符号列表 |
| `model` | 字符串，`at_least` 或 `only`，在元素列表非空时使用 |
| `formula` | 对象，元素计数，如 `{"C":2,"H":4}` |
| `stru` | 对象，结构图条件。可包含 `atom_list`（字符串数组）和 `bond_list`（数组的数组） |
| `topo` | 整数，拓扑 ID |

每个状态条件按所选模式使用元素、化学式、结构或拓扑 ID。

#### 计算参数 `params`

| 类型 | 字段 |
| --- | --- |
| 字符串 | `prec`、`lhfcalc`、`algo`、`gga`、`idipol`、`ldau` |
| 整数 | `encut`、`ismear`、`sigma`、`ispin`、`ldipol`、`idvw` |
| 数值 | `hfscreen`、`efield` |
| 原请求示例中的其他字段 | `nelect`、`nupdown`、`ibrion`、`isif`、`isym`（示例值为 `-1000`），`lsol`、`lreal`（示例值为空字符串） |

原文档用 `-1000` 表示反应计算参数中未指定的数值。两个接口的 `ivdw` 和 `idvw` 拼写在原参数表、请求示例和返回字段之间有出入，上表按各处原有写法列出。

### 活性中心相似性请求参数

| 字段 | 类型与含义 |
| --- | --- |
| `as_stru` | 对象，待查询的活性中心结构及检索数量参数 |
| `as_stru.cell` | 3 × 3 数值数组，每行一个晶胞矢量 |
| `as_stru.positions` | 数值数组的数组，每个原子对应一组三维坐标 |
| `as_stru.atomic_numbers` | 整数数组，每个原子对应一个原子序数。长度和顺序须与 `positions` 一致 |
| `as_stru.number` | 整数，检索数量参数，脚本示例为 `100` |
| `model_type` | 字符串，脚本示例为 `system` |

### 返回字段

两个接口在 HTTP `200` 时返回 JSON 对象。顶层 `code` 为整数，业务成功时为 `200`。顶层 `data` 为对象，包含 `count`（整数，匹配总数）和 `infos`（对象数组，当前页记录）。HTTP `401` 表示鉴权失败。

#### 体系、分子与催化剂 `data.infos[]`

| 字段 | 类型与含义 |
| --- | --- |
| `id`、`num_of_atoms` | 整数，记录 ID、原子数 |
| `formula`、`model_type`、`source` | 字符串，化学式、模块类型、来源 |
| `cry_sys`、`spa_gro`、`miller` | 晶系（原返回表标为可空）、空间群（整数）、米勒指数（字符串） |
| `as_mid`、`mol_mid`、`cata_mid` | 字符串或 `null`，活性位点、分子、催化剂的拓扑 ID |
| `fr_energy`、`zero_energy`、`wo_entrp` | 数值或 `null`，分别为电子能、总能量和去除熵项后的能量 |
| `prec`、`lhfcalc`、`algo`、`gga`、`ldipol`、`ldau`、`lsol`、`lreal` | 字符串或 `null`，计算参数 |
| `encut`、`nelect`、`ismear`、`sigma`、`idipol`、`ibrion`、`isif`、`isym`、`ivdw` | 整数或 `null`，计算参数 |
| `ispin`、`nupdown`、`hfscreen`、`efield` | 数值或 `null`，计算参数 |

#### 反应 `data.infos[]`

| 字段 | 类型与含义 |
| --- | --- |
| `id` | 整数，记录 ID |
| `type`、`source` | 字符串，反应类型、来源 |
| `reaction`、`catalyst` | 反应式和催化剂的 HTML 字符串，`catalyst` 可为 `null` |
| `h`、`ea` | 数值，反应焓和活化能 |
| `cry_sys`、`spa_gro`、`miller` | 晶系（字符串）、空间群（整数）、米勒指数（字符串），均可为 `null` |
| `prec`、`lhfcalc`、`algo`、`gga`、`ldipol`、`ldau` | 字符串或 `null`，计算参数 |
| `encut`、`ismear`、`hfscreen`、`idipol`、`ivdw` | 整数或 `null`，计算参数 |
| `sigma`、`efield` | 数值或 `null`，计算参数 |

#### 活性中心相似性 `data.infos[]`

| 字段 | 含义 |
| --- | --- |
| `id` | 匹配记录的 ID |
| `similarity` | 匹配记录与输入结构的相似度 |

调用脚本在 `code` 为 `200` 时读取 `data.infos`。脚本未说明相似度的取值范围、结果排序或是否返回总数。
