# L1F — 大型四足机器人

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
L1F/
├── README.md
├── meshes/
│   ├── L1F_trunk.STL              # 机身网格（common）
│   ├── L1F_trunk_load.STL         # 机身网格（load，含载荷）
│   ├── L1F_left_hip_link.STL      # 髋关节（左）
│   ├── L1F_left_thigh.STL         # 大腿（左）
│   ├── L1F_right_thigh.STL        # 大腿（右）
│   └── L1F_calf.STL               # 小腿
├── xacro/
│   ├── L1F.property.xacro              # 核心属性（关节、连杆参数）
│   ├── L1F.base_link.property.xacro     # 机身属性（common）
│   ├── L1F.base_link_load.property.xacro # 机身属性（load）
│   ├── extra/
│   │   ├── L1F.base_link.extra.collision.xacro
│   │   ├── L1F.base_link_load.extra.collision.xacro
│   │   ├── L1F.thigh.extra.collision.detailed.xacro
│   │   ├── L1F.thigh.extra.collision.simplified.xacro
│   │   ├── L1F.calf.extra.collision.detailed.xacro
│   │   └── L1F.calf.extra.collision.simplified.xacro
│   ├── urdf/
│   │   ├── L1F.common.urdf.xacro
│   │   ├── L1F.load.urdf.xacro
│   │   └── L1F.urdf.xacro
│   └── mjcf/
│       ├── L1F.common.actuator_sensor.mjcf.xacro
│       └── L1F.load.actuator_sensor.mjcf.xacro
├── urdf/
│   ├── L1F_common.urdf                   # 生成的 URDF（common，精细碰撞）
│   ├── L1F_load.urdf                     # 生成的 URDF（load，精细碰撞）
│   ├── L1F_common_simple_collision.urdf  # 简化碰撞体
│   ├── L1F_load_simple_collision.urdf
│   ├── L1F_common_no_mesh.urdf           # Isaac Gym 训练用（primitive visual）
│   └── L1F_load_no_mesh.urdf
├── mjcf/
│   ├── L1F_common.xml             # 生成的 MJCF（common）
│   ├── L1F_common_actuator_sensor.xml
│   ├── L1F_common_ground.xml
│   ├── L1F_common_test.xml
│   ├── L1F_common_actuator_sensor_test.xml
│   ├── L1F_common_ground_test.xml
│   ├── L1F_load.xml               # 生成的 MJCF（load）
│   ├── L1F_load_actuator_sensor.xml
│   ├── L1F_load_ground.xml
│   ├── L1F_load_stairs.xml
│   └── L1F_load_upper_stairs.xml
├── make_urdf.sh
├── make_no_mesh_urdf.py
└── make_mjcf.sh
```

## 构建

```bash
# URDF（精细 / 简化 / no_mesh 共 6 套）
bash make_urdf.sh

# MJCF（需先构建 URDF）
bash make_mjcf.sh
```
