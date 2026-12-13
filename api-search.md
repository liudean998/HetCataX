# 数据库检索 API 使用说明

## 1. API 使用指南

本文档介绍数据库的数据检索 API，涵盖 System（体系）、Molecule（分子）、Catalyst（催化剂）以及 Reaction（反应）模块。用户可通过 HTTP 请求提交元素组成、结构信息、对称性及计算参数等筛选条件，获取符合条件的数据。

调用 API 时，请在请求头 `Authorization` 中填写个人 Token，并根据所选接口构造 JSON 格式的请求体。以下以 Python 的 `requests` 库为例，演示如何查询数据并获取响应中的 `data` 字段。

### 1.1 使用示例（Python）

如未安装 `requests`，可执行：

```bash
pip install requests
```

```python
import requests

base_url = "https://your-api-host"  # 替换为实际 API 服务地址


def get_data_id():
    headers = {'Authorization': "token str"}

    payload = {
        'base': {
            'model': 0,
            'element': ['Cu'],
            'formula': {}
        },
        "abstract": {
            "num_of_atoms": [20, 40],
            "source": ""
        },
        "model_type": "catalyst"
    }

    response = requests.post(
        f'{base_url}/self_g/r_relax_details_auto/',
        json=payload,
        headers=headers
    )
    data = response.json()['data']
    return data
```

上述示例以包含 Cu 元素、原子数为 20–40 的 Catalyst 数据作为查询条件。

- `base_url`：API 服务的基础地址，请替换为实际地址。
- `Authorization`：个人 Token，请将 `token str` 替换为实际 Token，并妥善保管。
- `payload`：JSON 请求参数，根据不同接口及检索需求设置。
- `data`：接口响应 JSON 中的业务数据。

实际调用时，建议先检查 HTTP 状态码（例如使用 `response.raise_for_status()`），再读取响应内容。

> 示例中的 `/self_g/r_relax_details_auto/` 为使用示例提供的路径，并非下文原始接口文档中的 `/self_g/r_relax/`。该示例路径的完整参数约束及返回结构未在两份原始文档中提供，请以实际接口实现为准；调用下文接口时，应使用相应路径及请求参数。

具体 API 路径、请求参数的设置方式以及返回数据结构，请查看下文对应接口的详细说明。

### 1.2 接口概览

| 模块 | 请求方式 | API 路径 | 说明 |
|---|---|---|---|
| System / Molecule / Catalyst | POST | `/self_g/r_relax/` | 体系、分子和催化剂数据检索 |
| Reaction | POST | `/self_g/r_react/` | 反应数据检索 |

## 2. System / Molecule / Catalyst 检索接口

### 2.1 POST index 查询接口

POST /self_g/r_relax/

> Body 请求参数

```json
{
    "base": {
        "model": 0,
        "element": [
            "C"
        ],
        "formula": {},
        "id": -1000
    },
    "graph": {
        "atom_list": [],
        "atom_tag": [],
        "bond_list": []
    },
    "abstract": {
        "num_of_atoms": [
            100,
            100
        ],
        "source": "",
        "relax_type": 0
    },
    "symmetry": {
        "spa_gro": -1000,
        "cry_sys": "",
        "miller_index": []
    },
    "topo": {
        "mol_mid": -1000,
        "cata_mid": -1000,
        "as_mid": -1000
    },
    "params": {
        "prec": "",
        "encut": -1000,
        "nelect": -1000,
        "ismear": -1000,
        "sigma": -1000,
        "ispin": -1000,
        "nupdown": -1000,
        "lhfcalc": "",
        "hfscreen": -1000,
        "algo": "",
        "gga": "",
        "ldipol": "",
        "idipol": -1000,
        "efield": -1000,
        "ibrion": -1000,
        "isif": -1000,
        "isym": -1000,
        "ldau": "",
        "idvw": -1000,
        "lsol": "",
        "lreal": ""
    },
    "size": 10,
    "model_type": "system"
}
```

#### 2.2 请求参数

|名称|位置|类型|必选|说明|
|---|---|---|---|---|
|Authorization|header|string| 否 |none|
|body|body|object| 否 |none|
|» base|body|object| 是 |元素查询，对应index的输入框|
|»» model|body|integer| 是 |输入框左侧下拉框选择为only时，此值为1；其余选择均为0（默认为0）|
|»» element|body|[string]| 是 |输入框左侧下拉框内选项为Only、At Least时，输入框内的元素信息列表，例如输入框“C-H”，此字段内容["C","H"]|
|»» formula|body|object| 是 |输入框左侧下拉框内选项为Formula时，输入框内的信息：例如输入框为C2H4，此值应该为{"C":2,"H":4}；此时element和id值应该为空|
|»» id|body|integer| 是 |输入框左侧下拉框内选项为ID时，传输此值，element、formula为空|
|» graph|body|object| 是 |图结构查询，对应画板组件|
|»» atom_list|body|[string]| 是 |节点列表|
|»» atom_tag|body|[integer]| 是 |节点属性列表|
|»» bond_list|body|[integer]| 是 |边列表|
|» abstract|body|object| 是 |Filters组件中的Abstract部分；Filters组件的对应关系详见钉钉复用组件文档|
|»» num_of_atoms|body|[integer]| 是 |最小值最大值列表：[0,100]|
|»» source|body|string| 是 |none|
|»» relax_type|body|integer| 是 |Relax Type ,取值“slab”/"bulk"|
|» symmetry|body|object| 是 |Filters组件的Symmetry部分|
|»» spa_gro|body|integer| 否 |Space Group|
|»» cry_sys|body|string| 否 |Crystal System|
|»» miller_index|body|string| 否 |Miller Index|
|» topo|body|object| 是 |Filters组件的Topological Structure部分|
|»» mol_mid|body|integer| 是 |Molecule Topological ID|
|»» cata_mid|body|integer| 是 |Catslyst Topological ID|
|»» as_mid|body|integer| 是 |Active Sites Topological ID|
|» params|body|object| 是 |Filters组件的Params部分，对应前端页面大写|
|»» prec|body|string| 否 |none|
|»» encut|body|integer| 否 |none|
|»» nelect|body|integer| 否 |none|
|»» ismear|body|integer| 否 |none|
|»» sigma|body|number| 否 |none|
|»» nupdown|body|number| 否 |none|
|»» lhfcalc|body|string| 否 |none|
|»» hfscreen|body|number| 否 |none|
|»» algo|body|string| 否 |none|
|»» gga|body|string| 否 |none|
|»» ldipol|body|string| 否 |none|
|»» idipol|body|integer| 否 |none|
|»» efield|body|number| 否 |none|
|»» ldau|body|string| 否 |none|
|»» ivdw|body|integer| 否 |none|
|»» lsol|body|string| 否 |none|
|»» lreal|body|string| 否 |none|
|» size|body|integer| 是 |默认15；index页面中表格的显示条数|
|» page|body|integer| 是 |页码|
|» model_type|body|string| 是 |对应三个相似的模块，取值分别为system、molecule、catslyst|

##### 详细说明

**»» element**: 输入框左侧下拉框内选项为Only、At Least时，输入框内的元素信息列表，例如输入框“C-H”，此字段内容["C","H"]
此时formula和id值应该为空

> 返回示例

> 200 Response

```json
{
    "code": 200,
    "data": {
        "infos": [
            {
                "model_id": 34916,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "CH<sub>2</sub>OV<sub>48</sub>Cu<sub>16</sub>Ta<sub>32</sub>",
                "id": 30375,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 34916,
                "cata_mid": [
                    34915
                ],
                "mol_mid": [
                    34914
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    2,
                    2,
                    1
                ],
                "model_type": "System"
            },
            {
                "model_id": 34927,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "C<sub>2</sub>H<sub>2</sub>As<sub>48</sub>Si<sub>48</sub>",
                "id": 30382,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 34927,
                "cata_mid": [
                    34926
                ],
                "mol_mid": [
                    34675
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    1,
                    2,
                    0
                ],
                "model_type": "System"
            },
            {
                "model_id": 35039,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "CH<sub>3</sub>Al<sub>64</sub>Sc<sub>32</sub>",
                "id": 30448,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 35039,
                "cata_mid": [
                    35038
                ],
                "mol_mid": [
                    34700
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    2,
                    1,
                    1
                ],
                "model_type": "System"
            },
            {
                "model_id": 35670,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "CH<sub>2</sub>OS<sub>64</sub>Fe<sub>16</sub>Ni<sub>16</sub>",
                "id": 30820,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 35670,
                "cata_mid": [
                    35669
                ],
                "mol_mid": [
                    34914
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    1,
                    0,
                    0
                ],
                "model_type": "System"
            },
            {
                "model_id": 35785,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "C<sub>2</sub>HOMn<sub>72</sub>Si<sub>24</sub>",
                "id": 30889,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 35785,
                "cata_mid": [
                    35784
                ],
                "mol_mid": [
                    34731
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    2,
                    2,
                    1
                ],
                "model_type": "System"
            },
            {
                "model_id": 35891,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "C<sub>2</sub>HOPt<sub>60</sub>Ti<sub>36</sub>",
                "id": 30954,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 35891,
                "cata_mid": [
                    35890
                ],
                "mol_mid": [
                    34731
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    1,
                    2,
                    1
                ],
                "model_type": "System"
            },
            {
                "model_id": 36277,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "CH<sub>2</sub>OCo<sub>24</sub>Mn<sub>24</sub>Si<sub>48</sub>",
                "id": 31186,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 36277,
                "cata_mid": [
                    36276
                ],
                "mol_mid": [
                    34785
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    2,
                    1,
                    0
                ],
                "model_type": "System"
            },
            {
                "model_id": 36534,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "C<sub>2</sub>HOGa<sub>18</sub>Sb<sub>18</sub>Ti<sub>60</sub>",
                "id": 31340,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 36534,
                "cata_mid": [
                    36533
                ],
                "mol_mid": [
                    35259
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    2,
                    1,
                    0
                ],
                "model_type": "System"
            },
            {
                "model_id": 37334,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "CH<sub>2</sub>OY<sub>24</sub>In<sub>48</sub>Ni<sub>24</sub>",
                "id": 31825,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 37334,
                "cata_mid": [
                    37333
                ],
                "mol_mid": [
                    34785
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    1,
                    2,
                    0
                ],
                "model_type": "System"
            },
            {
                "model_id": 38103,
                "num_of_atoms": 100,
                "source": "OC20",
                "formula": "C<sub>2</sub>HOY<sub>36</sub>In<sub>60</sub>",
                "id": 32282,
                "prec": null,
                "encut": 350,
                "nelect": null,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "nupdown": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "efield": null,
                "ibrion": 2,
                "isif": 0,
                "isym": 0,
                "ldau": null,
                "ivdw": null,
                "lsol": null,
                "lreal": "A",
                "as_mid": 38103,
                "cata_mid": [
                    38102
                ],
                "mol_mid": [
                    35259
                ],
                "spa_gro": 1,
                "cry_sys": null,
                "miller": [
                    1,
                    0,
                    2
                ],
                "model_type": "System"
            }
        ],
        "ids": [
            30375,
            30382,
            30448,
            30820,
            30889,
            30954,
            31186,
            31340,
            31825,
            32282,
            32567,
            32654,
            32755,
            32943,
            32983,
            33130,
            33365,
            33504,
            33543,
            33751,
            33823,
            34373,
            34424,
            34540,
            34541,
            34575,
            34611,
            34655,
            34722,
            34759,
            35144,
            35153,
            35233,
            35381,
            35388,
            35497,
            35541,
            35603,
            35763,
            35788,
            35893,
            36014,
            36070,
            36739,
            36856,
            37020,
            37034,
            37440,
            37596,
            37626,
            37650,
            37774,
            37894,
            37906,
            37992,
            38048,
            38133,
            38235,
            38356,
            38400,
            38569,
            39022,
            39081,
            39481,
            39625,
            39867,
            40268,
            40306,
            40308,
            40449,
            40523,
            40823,
            40914,
            41126,
            41170,
            41207,
            41247,
            41298,
            41313,
            41406,
            41923,
            41957,
            42195,
            42453,
            42526,
            42582,
            42757,
            42828,
            42886,
            42941,
            43078,
            43186,
            43262,
            43300,
            43475,
            43481,
            43507,
            43629,
            43786,
            44053,
            44240,
            44309,
            44375,
            44570,
            44947,
            44979,
            45022,
            45046,
            45234,
            45254,
            45445,
            45502,
            45510,
            45542,
            45564,
            45835,
            45905,
            46109,
            46123,
            46252,
            46310,
            46376,
            46381,
            46416,
            46843,
            46910,
            46963,
            47279,
            47355,
            47446,
            47913,
            47938,
            48244,
            48411,
            48656,
            48662,
            48872,
            49157,
            49366,
            49501,
            49532,
            49546,
            49607,
            49654,
            49659,
            49821,
            49824,
            49972,
            50015,
            50072,
            50352,
            50354,
            50519,
            50561,
            50625,
            51024,
            51128,
            51472,
            51673,
            51674,
            51795,
            51968,
            52152,
            52232,
            52393,
            52427,
            52875,
            52929,
            53207,
            53385,
            53443,
            53457,
            53478,
            53594,
            53712,
            53791,
            53872,
            53992,
            54040,
            54073,
            54116,
            54152,
            54253,
            54257,
            54284,
            54314,
            54315,
            54321,
            54322,
            54507,
            54562,
            54595,
            54598,
            54630,
            54633,
            54743,
            54789,
            54818,
            54894,
            54982,
            55399,
            55798,
            56151,
            56346,
            56354,
            56380,
            56517,
            56742,
            56907,
            57033,
            57112,
            57131,
            57211,
            57342,
            57428,
            57586,
            57638,
            57663,
            57787,
            57816,
            58219,
            58279,
            58498,
            58502,
            58528,
            58749,
            59089,
            59133
        ]
    }
}
```

> 401 Response

```json
{}
```

#### 2.3 返回结果

|状态码|状态码含义|说明|数据模型|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|
|401|[Unauthorized](https://tools.ietf.org/html/rfc7235#section-3.1)|none|Inline|

#### 2.4 返回数据结构

状态码 **200**

|名称|类型|必选|约束|中文名|说明|
|---|---|---|---|---|---|
|» code|integer|true|none|状态码|200成功，其余均异常|
|» data|object|true|none||none|
|»» infos|[object]|true|none||表格第一页内容|
|»»» id|integer|true|none||每条数据ID值，为必须显示字段|
|»»» num_of_atoms|integer|true|none||Atoms Number （Abstract部分）|
|»»» formula|string|true|none||Formula （Abstract部分）|
|»»» model_type|string|true|none||Model Type（Abstract部分）|
|»»» source|string|true|none||Source（Abstract部分）|
|»»» cry_sys|null|true|none||Crystal System（Symmetry部分）|
|»»» spa_gro|integer|true|none||Space Group（Symmetry部分）|
|»»» miller|string|true|none||Miler Index（Symmetry部分）|
|»»» as_mid|string¦null|true|none||Active Sites Topological ID (Topological Structure部分)|
|»»» mol_mid|string¦null|true|none||Molecule Topological ID (Topological Structure部分)|
|»»» cata_mid|string¦null|true|none||Catalyst Topological ID (Topological Structure部分)|
|»»» fr_energy|number¦null|true|none||Electronic Energy (Thermodynamics部分）|
|»»» zero_energy|number¦null|true|none||Total Energy (Thermodynamics部分）|
|»»» wo_entrp|number¦null|true|none||Without Entrop (Thermodynamics部分）|
|»»» prec|string¦null|true|none||（Params部分，对应大写）|
|»»» encut|integer¦null|true|none||（Params部分，对应大写）|
|»»» nelect|integer¦null|true|none||（Params部分，对应大写）|
|»»» ismear|integer¦null|true|none||（Params部分，对应大写）|
|»»» sigma|integer¦null|true|none||（Params部分，对应大写）|
|»»» ispin|number¦null|true|none||（Params部分，对应大写）|
|»»» nupdown|number¦null|true|none||（Params部分，对应大写）|
|»»» lhfcalc|string¦null|true|none||（Params部分，对应大写）|
|»»» hfscreen|number¦null|true|none||（Params部分，对应大写）|
|»»» algo|string¦null|true|none||（Params部分，对应大写）|
|»»» gga|string¦null|true|none||（Params部分，对应大写）|
|»»» ldipol|string¦null|true|none||（Params部分，对应大写）|
|»»» idipol|integer¦null|true|none||none|
|»»» efield|number¦null|true|none||（Params部分，对应大写）|
|»»» ibrion|integer¦null|true|none||（Params部分，对应大写）|
|»»» isif|integer¦null|true|none||（Params部分，对应大写）|
|»»» isym|integer¦null|true|none||（Params部分，对应大写）|
|»»» ldau|string¦null|true|none||（Params部分，对应大写）|
|»»» ivdw|integer¦null|true|none||（Params部分，对应大写）|
|»»» lsol|string¦null|true|none||（Params部分，对应大写）|
|»»» lreal|string¦null|true|none||（Params部分，对应大写）|
|»» count|integer|true|none||满足条件的数据总数|

## 3. Reaction 检索接口

### 3.1 POST index 查询接口
> 请求路径：/api/self_g/r_react/\
> 请求方式：POST\

#### 3.2 请求参数

|名称|位置|类型|必选|说明|
|---|---|---|---|---|
|Authorization|header|string| 否 |none|
|body|body|object| 否 |none|
|» is|body|[object]| 是 |反应检索框，IS部分|
|»» element|body|[string]| 是 |1.元素列表，例['C','H'],类似System模块index的输入框，只能输入元素周期表中的元素，|
|»» model|body|string| 是 |左侧下拉框选项，选项：‘at_least’,'only'，只在element非空时使用；|
|»» formula|body|object| 是 |左侧下拉框为Formula时，此字段对应输入框内容，例如输入框为C2H4，此值应为{'C':2,'H':4}|
|»» stru|body|object| 是 |左侧下拉框为Stru时，此字段对应前端选择的画板组件内容，与element、formula和topo互斥|
|»»» atom_list|body|[string]| 否 |none|
|»»» bond_list|body|[array]| 否 |none|
|»» topo|body|integer| 是 |左侧下拉框为Topological ID时，此字段对应输入框内数字，与stru、formula和element互斥|
|» ts|body|[object]| 是 |反应检索框，TS部分,同IS|
|»» element|body|[string]| 是 |none|
|»» model|body|string| 是 |none|
|»» formula|body|object| 是 |none|
|»» stru|body|object| 是 |none|
|»»» atom_list|body|[string]| 否 |none|
|»»» bond_list|body|[array]| 否 |none|
|»» topo|body|integer| 是 |none|
|» fs|body|[object]| 是 |反应检索框，FS部分,同IS|
|»» element|body|[string]| 是 |none|
|»» model|body|string| 是 |none|
|»» formula|body|object| 是 |none|
|»» stru|body|object| 是 |none|
|»»» atom_list|body|[string]| 否 |none|
|»»» bond_list|body|[array]| 否 |none|
|»» topo|body|integer| 是 |none|
|» cata|body|object| 是 |反应检索框，Cata部分|
|»» element|body|[string]| 是 |同上|
|»» model|body|string| 是 |同上|
|»» topo|body|integer| 是 |同上|
|» abstract|body|object| 是 |Filters组件，Abstract部分|
|»» reactant_num|body|[integer]| 是 |Number of Reactants|
|»» product_num|body|[integer]| 是 |Number of Products|
|»» barrier|body|[number]| 是 |Barrier Energy,长度为2的列表，分别对应最小值和最大值，默认[-100,100]|
|»» enthalpy|body|[number]| 是 |Enthalpy，长度为2的列表，分别对应最小值和最大值，默认[-100,100]|
|» symmetry|body|object| 是 |Filters组件，Symmetry部分；同System模块|
|»» cry_sys|body|string| 是 |none|
|»» spa_gro|body|integer| 是 |none|
|»» miller_index|body|[string]| 是 |none|
|» params|body|object| 是 |Filters组件，Params部分；同System模块，数字空值为-1000|
|»» prec|body|string| 是 |none|
|»» encut|body|integer| 是 |none|
|»» ismear|body|integer| 是 |none|
|»» sigma|body|integer| 是 |none|
|»» ispin|body|integer| 是 |none|
|»» lhfcalc|body|string| 是 |none|
|»» hfscreen|body|number| 是 |none|
|»» algo|body|string| 是 |none|
|»» gga|body|string| 是 |none|
|»» ldipol|body|integer| 是 |none|
|»» idipol|body|string| 是 |none|
|»» efield|body|number| 是 |none|
|»» ldau|body|string| 是 |none|
|»» idvw|body|integer| 是 |none|
|» size|body|integer| 是 |表格显示条数，默认15|
|» page|body|integer| 是 |none|

##### 详细说明

**»» element**: 1.元素列表，例['C','H'],类似System模块index的输入框，只能输入元素周期表中的元素，
 2. 左侧下拉框为At Least时，显示“C-C”,Only时显示“C,C”
 3.与formula、stru和topo互斥，即其余选项有内容时，此项为空；

**»» formula**: 左侧下拉框为Formula时，此字段对应输入框内容，例如输入框为C2H4，此值应为{'C':2,'H':4}
与element、stru和topo互斥

> 请求示例
```json
{
    "is": [
        {
            "element": [
                "C"
            ],
            "model": "at_least",
            "stru": {
            },
            "topo": -1000
        }
    ],
    "ts": [],
    "fs": [],
    "cata": {
        "element": [
            "Cu"
        ],
        "model": "at_least",
        "topo": {}
    },
    "abstract": {
        "reactant_num": [
            0,5
        ],
        "product_num": [
        ],
        "barrier": [
            0, 8
        ],
        "enthalpy": [
            -10,
            10
        ]
    },
    "symmetry": {
        "cry_sys": "",
        "spa_gro": -1000,
        "miller_index":[]
    },
    "params": {
        "prec": "",
        "encut": 350,
        "nelect": -1000,
        "ismear": -1000,
        "sigma": -1000,
        "ispin": -1000,
        "nupdown": -1000,
        "lhfcalc": "",
        "hfscreen": -1000,
        "algo": "",
        "gga": "",
        "ldipol": -1000,
        "efield": -1000,
        "ibrion": -1000,
        "isif": -1000,
        "isym": -1000,
        "ldau": "",
        "idvw": -1000,
        "lsol": "",
        "lreal": ""
    }
}
```
> 200 Response

```json
{
    "code": 200,
    "data": {
        "ids": [
            2192,
            2945,
            3332,
            3411,
            3810,
            3846,
            4137,
            4245,
            4345,
            4972,
            5769,
            6544,
            9119,
            10568
        ],
        "infos": [
            {
                "id": 2192,
                "reaction": "C<sub>2</sub> -> C<sub>2</sub>",
                "catalyst": "H<sub>112</sub>K<sub>48</sub>Cu<sub>32</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 2945,
                "reaction": "C<sub>2</sub>H<sub>3</sub> -> C<sub>2</sub>H<sub>3</sub>",
                "catalyst": "Rh<sub>32</sub>Zr<sub>96</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 3332,
                "reaction": "C<sub>2</sub>H<sub>4</sub>O<sub>2</sub -> C<sub>2</sub>H<sub>4</sub>O<sub>2</sub",
                "catalyst": "Cu<sub>16</sub>Ti<sub>16</sub>Zr<sub>16</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 3411,
                "reaction": "C<sub>2</sub>H<sub>5</sub> -> HO + C<sub>2</sub>H<sub>4</sub",
                "catalyst": "C<sub>2</sub>H<sub>5</sub>Co<sub>16</sub>Te<sub>32</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 3810,
                "reaction": "C<sub>2</sub>H<sub>5</sub> -> C<sub>2</sub>H<sub>5</sub>",
                "catalyst": "C<sub>2</sub>H<sub>5</sub>Co<sub>16</sub>Te<sub>32</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 3846,
                "reaction": "C -> C",
                "catalyst": "C<sub>16</sub>Al<sub>32</sub>Mo<sub>48</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 4137,
                "reaction": " -> ",
                "catalyst": "CH<sub>3</sub>OAl<sub>16</sub>Ga<sub>16</sub>Ir<sub>32</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 4245,
                "reaction": "C<sub>2</sub>H<sub>3</sub>O<sub>2</sub -> H + C<sub>2</sub>H<sub>2</sub>O<sub>2</sub",
                "catalyst": "C<sub>2</sub>H<sub>2</sub>O<sub>2</sub>Y<sub>24</sub>Rh<sub>8</sub>Si<sub>24</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 4345,
                "reaction": "C<sub>2</sub>H<sub>6</sub> -> C<sub>2</sub>H<sub>6</sub>",
                "catalyst": "NO<sub>3</sub>W<sub>16</sub>Mo<sub>16</sub>Ta<sub>32</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 4972,
                "reaction": "C<sub>2</sub> -> C<sub>2</sub>",
                "catalyst": "HK<sub>32</sub>S<sub>32</sub>Hg<sub>16</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 5769,
                "reaction": "C<sub>2</sub>H<sub>4</sub>O<sub>2</sub -> HO + C<sub>2</sub>H<sub>2</sub>O + ",
                "catalyst": "C<sub>2</sub>S<sub>36</sub>Sn<sub>18</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 6544,
                "reaction": "C<sub>2</sub>HO<sub>2</sub -> C<sub>2</sub>HO<sub>2</sub",
                "catalyst": "C<sub>2</sub>H<sub>3</sub>OCa<sub>60</sub>Pt<sub>36</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": null,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 9119,
                "reaction": "C<sub>2</sub>H<sub>4</sub> -> HO + C<sub>2</sub>H<sub>3</sub",
                "catalyst": "S<sub>20</sub>Hg<sub>20</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            },
            {
                "id": 10568,
                "reaction": "C<sub>2</sub>H<sub>4</sub> -> H + C<sub>2</sub>H<sub>3</sub>",
                "catalyst": "S<sub>20</sub>Hg<sub>20</sub>",
                "params": null,
                "type": "ar",
                "source": "OC20",
                "cry_sys": null,
                "spa_gro": 1,
                "miller": null,
                "prec": null,
                "encut": 350,
                "ismear": null,
                "sigma": null,
                "ispin": null,
                "lhfcalc": null,
                "hfscreen": null,
                "algo": null,
                "gga": "RP",
                "ldipol": null,
                "idipol": null,
                "efield": null,
                "ldau": null,
                "ivdw": null
            }
        ]
    }
}
```

> 401 Response

```json
{}
```

#### 3.3 返回结果

|状态码|状态码含义|说明|数据模型|
|---|---|---|---|
|200|[OK](https://tools.ietf.org/html/rfc7231#section-6.3.1)|none|Inline|
|401|[Unauthorized](https://tools.ietf.org/html/rfc7235#section-3.1)|none|Inline|

#### 3.4 返回数据结构

状态码 **200**

|名称|类型|必选|约束|中文名|说明|
|---|---|---|---|---|---|
|» code|integer|true|none||200|
|» data|object|true|none||查询id值和table首页信息|
|»» count|integer|true|none||满足查询条件信息数量|
|»» infos|[object]|true|none||table首页信息|
|»»» id|integer|true|none||ID|
|»»» type|string|true|none||Type；（Abstract部分）|
|»»» reaction|string|true|none||Reaction；Html字符串；（Abstract部分）|
|»»» catalyst|string¦null|true|none||Catalyst; Html字符串；（Abstract部分）|
|»»» source|string|true|none||Source；（Abstract部分）|
|»»» h|number|true|none||none|
|»»» ea|number|true|none||none|
|»»» cry_sys|string¦null|true|none||Crystal System （Symmetry部分）|
|»»» spa_gro|integer¦null|true|none||Space Group（Symmetry部分）|
|»»» miller|string¦null|true|none||Miller Index （Symmetry部分）|
|»»» prec|string¦null|true|none||以下均为Params部分，对应前端大写字段|
|»»» encut|integer¦null|true|none||none|
|»»» ismear|integer¦null|true|none||none|
|»»» sigma|number¦null|true|none||none|
|»»» lhfcalc|string¦null|true|none||none|
|»»» hfscreen|integer¦null|true|none||none|
|»»» algo|string¦null|true|none||none|
|»»» gga|string¦null|true|none||none|
|»»» ldipol|string¦null|true|none||none|
|»»» idipol|integer¦null|true|none||none|
|»»» efield|number¦null|true|none||none|
|»»» ldau|string¦null|true|none||none|
|»»» ivdw|integer¦null|true|none||none|
