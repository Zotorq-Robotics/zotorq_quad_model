# M6 — 小型四足机器人

---

## 规格参数

| 属性 | 值 |
|------|------|
| 机身质量（common） | ≈ 13.9 kg |
| 负载质量（load）   | ≈ 5.8 kg |
| 机身尺寸           | 430 × 255 × 130 mm |
| 大腿长度           | 250 mm |
| 小腿长度           | 240 mm |
| 关节极限力矩       | 90 N·m |
| 关节最高转速       | 18.0 rad/s |
| 减速比             | 18 : 1 |

## 目录结构

```
M6/
├── README.md
├── meshes/
│   ├── M6_trunk.STL               # 机身网格
│   ├── M6_trunk_simplify.STL      # 机身简化网格
│   ├── M6_base_load.STL           # 顶部载荷网格
│   ├── M6_hip_link.STL            # 髋关节
│   ├── M6_left_thigh.STL          # 大腿（左）
│   ├── M6_right_thigh.STL         # 大腿（右）
│   └── M6_calf.STL                # 小腿
├── xacro/
│   ├── M6.property.xacro               # 核心属性（关节、连杆参数）
│   ├── M6.base_load.property.xacro      # 机身及载荷属性
│   ├── extra/
│   │   ├── M6.base_link.extra.collision.xacro
│   │   ├── M6.thigh.extra.collision.xacro
│   │   └── M6.calf.extra.collision.xacro
│   ├── urdf/
│   │   ├── M6.common.urdf.xacro
│   │   ├── M6.load.urdf.xacro
│   │   └── M6.urdf.xacro
│   └── mjcf/
│       ├── M6.common.actuator_sensor.mjcf.xacro
│       └── M6.load.actuator_sensor.mjcf.xacro
├── urdf/
│   ├── M6_common.urdf             # 生成的 URDF（common）
│   └── M6_load.urdf               # 生成的 URDF（load）
├── mjcf/
│   ├── M6_common.xml              # 生成的 MJCF（common）
│   ├── M6_common_actuator_sensor.xml
│   ├── M6_common_ground.xml
│   ├── M6_load.xml                # 生成的 MJCF（load）
│   ├── M6_load_actuator_sensor.xml
│   └── M6_load_ground.xml
├── make_urdf.sh
└── make_mjcf.sh
```

## 构建

```bash
# URDF
bash make_urdf.sh

# MJCF（需先构建 URDF）
bash make_mjcf.sh
```
