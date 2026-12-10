# L1E — 大型四足机器人

---

## 规格参数

| 属性 | 值 |
|------|------|
| 机身质量（common） | ≈ 31.8 kg |
| 机身质量（load）   | ≈ 41.2 kg |
| 机身尺寸           | 538 × 304 × 188 mm |
| 大腿长度           | 300 mm |
| 关节极限力矩       | 330 N·m |
| 关节最高转速       | 12.88 rad/s |
| 减速比             | 24 : 1 |

## 目录结构

```
L1E/
├── README.md
├── meshes/
│   ├── L1E_trunk.STL              # 机身网格（common）
│   ├── L1E_trunk_load.STL         # 机身网格（load，含载荷）
│   ├── L1E_left_hip_link.STL      # 髋关节（左）
│   ├── L1E_left_thigh.STL         # 大腿（左）
│   ├── L1E_right_thigh.STL        # 大腿（右）
│   └── L1E_calf.STL               # 小腿
├── xacro/
│   ├── L1E.property.xacro              # 核心属性（关节、连杆参数）
│   ├── L1E.base_link.property.xacro     # 机身属性（common）
│   ├── L1E.base_link_load.property.xacro # 机身属性（load）
│   ├── extra/
│   │   ├── L1E.base_link.extra.collision.xacro
│   │   ├── L1E.base_link_load.extra.collision.xacro
│   │   ├── L1E.thigh.extra.collision.xacro
│   │   └── L1E.calf.extra.collision.xacro
│   ├── urdf/
│   │   ├── L1E.common.urdf.xacro
│   │   ├── L1E.load.urdf.xacro
│   │   └── L1E.urdf.xacro
│   └── mjcf/
│       ├── L1E.common.actuator_sensor.mjcf.xacro
│       └── L1E.load.actuator_sensor.mjcf.xacro
├── urdf/
│   ├── L1E_common.urdf            # 生成的 URDF（common）
│   └── L1E_load.urdf              # 生成的 URDF（load）
├── mjcf/
│   ├── L1E_common.xml             # 生成的 MJCF（common）
│   ├── L1E_common_actuator_sensor.xml
│   ├── L1E_common_ground.xml
│   ├── L1E_load.xml               # 生成的 MJCF（load）
│   ├── L1E_load_actuator_sensor.xml
│   └── L1E_load_ground.xml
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
