# 四足机器人模块

基于 ROS Xacro 参数化建模，同一套 xacro 源文件同时生成 URDF（ROS/Gazebo）和 MJCF（MuJoCo）两种格式。

---

## 目录结构

```
quadruped/
├── README.md                     # ← 本文件
├── L1E/                          # L1E 型号（大型四足）
│   ├── README.md
│   ├── meshes/                   # 3D 网格模型 (.STL)
│   ├── xacro/                    # 参数属性定义
│   │   ├── L1E.property.xacro
│   │   ├── L1E.base_link.property.xacro
│   │   ├── L1E.base_link_load.property.xacro
│   │   ├── extra/                # 额外碰撞体定义
│   │   ├── urdf/                 # URDF 聚合 xacro
│   │   └── mjcf/                 # MJCF 聚合 xacro
│   ├── urdf/                     # 生成的 URDF 文件
│   ├── mjcf/                     # 生成的 MJCF 文件
│   ├── make_urdf.sh
│   └── make_mjcf.sh
├── L1F/                          # L1F 型号（大型四足，多套碰撞体）
│   ├── README.md
│   ├── meshes/
│   ├── xacro/                    # 精细 / 简化两套碰撞体
│   ├── urdf/                     # 精细 / 简化 / no_mesh 三套 URDF
│   ├── mjcf/
│   ├── make_urdf.sh
│   ├── make_no_mesh_urdf.py
│   └── make_mjcf.sh
├── M6/                           # M6 型号（小型四足）
│   ├── README.md
│   ├── meshes/
│   ├── xacro/
│   ├── urdf/
│   ├── mjcf/
│   ├── make_urdf.sh
│   └── make_mjcf.sh
├── xacro/                        # 共享 xacro 模板
│   ├── zotorq.quadruped.urdf.xacro       # URDF 聚合入口
│   ├── zotorq.quadruped.base.xacro       # 机身 base_link 定义
│   ├── zotorq.quadruped.leg.xacro        # 腿部宏（四腿对称实例化）
│   ├── zotorq.quadruped.materials.xacro  # 材质颜色定义
│   ├── zotorq.quadruped.mujoco.xacro     # MuJoCo 编译器选项
│   └── mjcf/
│       ├── zotorq.quadruped.actuator_sensor.mjcf.xacro
│       └── zotorq.quadruped.ground.mjcf.xacro
└── utils/                        # 构建工具脚本
    ├── mjcf/
    │   ├── make_mjcf_utils.sh    # MJCF 构建通用函数
    │   ├── set_base_link.py      # 添加 freejoint、IMU 传感器
    │   ├── set_geom_group.py     # 设置碰撞体可见组
    │   └── set_joint_dynamics.py # 复制关节阻尼/摩擦属性
    └── calcute_calf_collision/   # 小腿碰撞体计算工具
```

---

## 腿部构型

L1E / L1F / M6 三个型号均采用标准四足构型，每条腿 3 个主动自由度：

| 关节 | 类型 | 轴 | 说明 |
|------|------|-----|------|
| Abad（髋关节外摆） | revolute | X | 侧向摆动 |
| Hip（髋关节前摆）  | revolute | Y | 前后摆动 |
| Knee（膝关节）     | revolute | Y | 前后摆动 |

腿部命名：**FL**（左前）、**FR**（右前）、**RL**（左后）、**RR**（右后）。
通过 `left_right_sign` / `front_rear_sign` 参数对称实例化，自动处理镜像网格加载和惯性张量符号。

---

## 变体说明

每个型号提供两种变体：

- **common**：仅机身（`base_link`），不含顶部载荷
- **load**：机身顶部带有载荷（雷达、摄像头等传感器组），添加 `base_load` 连杆

---

## L1F 型号说明

L1F 是大型四足型号，腿部构型与 L1E 相同，主要规格如下：

| 属性 | 值 |
|------|------|
| 机身质量（common） | ≈ 31.8 kg |
| 机身质量（load）   | ≈ 41.2 kg |
| 机身尺寸           | 538 × 304 × 188 mm |
| 大腿 / 小腿长度    | 300 / 310 mm |
| 关节极限力矩       | 330 N·m |
| 关节最高转速       | 12.88 rad/s |
| 减速比             | 24 : 1 |

### URDF 变体

通过顶层 xacro 的 `collision_variant` 参数（`detailed` / `simplified`）选择碰撞体精度，`make_urdf.sh` 一次生成全部 6 个 URDF：

| 输出文件 | 碰撞体 | Visual | 用途 |
|----------|--------|--------|------|
| `L1F_common.urdf` / `L1F_load.urdf` | 精细（大小腿各 3/4 个） | STL mesh | Gazebo / MuJoCo sim2sim |
| `L1F_common_simple_collision.urdf` / `L1F_load_simple_collision.urdf` | 简化（各 2 个 OBB） | STL mesh | 对比 visual 与碰撞体 |
| `L1F_common_no_mesh.urdf` / `L1F_load_no_mesh.urdf` | 简化 | primitive | Isaac Gym 大规模训练 |

`make_no_mesh_urdf.py` 负责把简化碰撞体转成 primitive visual，并移除 hip 的 visual/collision。
执行 `bash make_urdf.sh --mjcf` 可在生成 URDF 后继续构建 MJCF。

### MJCF 变体

`mjcf/` 下除 `L1F_common` / `L1F_load` 外，还提供：

- `L1F_*_actuator_sensor.xml`：带执行器与传感器
- `L1F_*_ground.xml`：带地面场景
- `L1F_load_stairs.xml` / `L1F_load_upper_stairs.xml`：楼梯场景
- `L1F_*_test.xml`：调试用变体

---

## 共享 xacro 设计

### 参数化架构

所有属性（质量、惯量、关节限位、动力学参数）定义在型号专属的 `*.property.xacro` 中，共享模板通过 `${property_name}` 引用，实现**数据与结构分离**。

### 额外碰撞体（Extra Collision）

STL 网格复杂不适合直接用作碰撞体，因此在小腿、大腿、基座等处通过独立的 `*.extra.collision.xacro` 文件定义简化的碰撞几何体（长方体、圆柱组合），精确包裹 STL 外形。

### 镜像对称处理

惯性张量中符号相关的分量（`ixy`、`ixz`、`iyz`）在四条腿之间通过 `left_right_sign` / `front_rear_sign` 自动取反，保证动力学一致性。

---

## 构建方法

### 构建 URDF

```bash
cd quadruped/L1E    # 或 L1F / M6
bash make_urdf.sh
```

### 构建 MJCF

`make_mjcf.sh` 包含以下后处理流程：

1. **URDF → MJCF 编译**：使用 MuJoCo `compile` 工具转换
2. **添加 `autolimits`**：确保关节限位生效
3. **添加 freejoint & IMU**：`set_base_link.py` 为机身添加浮动基座和 IMU 传感器
4. **设置碰撞体可见组**：`set_geom_group.py` 使碰撞体默认不可见
5. **复制关节动力学参数**：`set_joint_dynamics.py` 从 URDF 读取阻尼写入 MJCF
6. **生成执行器 & 传感器**：actuator_sensor xacro 模板生成电机和传感器描述
7. **生成带地面场景**：ground xacro 模板组合完整仿真场景

```bash
cd quadruped/L1E    # 或 L1F / M6
bash make_mjcf.sh
```

---

## 使用示意

### ROS

```bash
rosrun robot_state_publisher robot_state_publisher \
  /path/to/quadruped/L1E/urdf/L1E_common.urdf
```

### MuJoCo

```python
import mujoco
model = mujoco.MjModel.from_xml_path("quadruped/L1E/mjcf/L1E_common_ground.xml")
data = mujoco.MjData(model)
```
