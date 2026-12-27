# 四足机器人模块

基于 ROS Xacro 参数化建模，同一套 xacro 源文件同时生成 URDF（ROS/Gazebo）和 MJCF（MuJoCo）两种格式。M7W 为特例，不经过 xacro，详见 [M7W 型号说明](#m7w-型号说明)。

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
├── M7W/                          # M7W 型号（轮足，无 xacro）
│   ├── meshes/                   # 9 个 STL（trunk + FL/FR 各 4 个）
│   ├── urdf/
│   │   └── m7w.urdf
│   └── mjcf/
│       ├── M7W.xml
│       ├── scene.xml             # 含 20cm 上下台阶与箱体
│       ├── scene_flat.xml        # 纯平地场景
│       └── terrain_assets/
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

L1E / L1F / M6 三个型号均采用标准四足构型，每条腿 3 个主动自由度（M7W 为轮足构型，见下文）：

| 关节 | 类型 | 轴 | 说明 |
|------|------|-----|------|
| Abad（髋关节外摆） | revolute | X | 侧向摆动 |
| Hip（髋关节前摆）  | revolute | Y | 前后摆动 |
| Knee（膝关节）     | revolute | Y | 前后摆动 |

腿部命名：**FL**（左前）、**FR**（右前）、**RL**（左后）、**RR**（右后）。
通过 `left_right_sign` / `front_rear_sign` 参数对称实例化，自动处理镜像网格加载和惯性张量符号。

---

## 变体说明

L1E / L1F / M6 提供两种变体（M7W 无此划分）：

- **common**：仅机身（`base_link`），不含顶部载荷
- **load**：机身顶部带有载荷（雷达、摄像头等传感器组），添加 `base_load` 连杆

---

## M7W 型号说明

M7W 是轮足构型，与其他型号差异较大：

- **无 xacro 源文件**：不使用共享 xacro 模板，也没有 `make_urdf.sh` / `make_mjcf.sh` 构建脚本。`urdf/m7w.urdf` 与 `mjcf/M7W.xml` 直接维护，其中 MJCF 由 URDF 人工翻译而来。
- **无 common / load 变体**：单一模型，机身固定包含前后雷达与前后相机坐标系。
- **轮足构型**：每条腿 4 个主动自由度，共 16 个：

| 关节 | 类型 | 轴 | 说明 |
|------|------|-----|------|
| hipx | revolute | X | 髋关节外摆 |
| hipy | revolute | Y | 髋关节前摆 |
| knee | revolute | Y | 膝关节前摆 |
| wheel | revolute | Y | 轮毂电机驱动，±21.6 N·m / 79.3 rad/s |

腿部命名：**FL**（左前）、**FR**（右前）、**HL**（左后）、**HR**（右后）；不同于其他型号的 `RL` / `RR`。
每条腿的关节依次为 `<leg>_hipx_joint`、`<leg>_hipy_joint`、`<leg>_knee_joint`、`<leg>_wheel_joint`。

- **网格复用**：`meshes/` 仅提供 trunk 及 FL / FR 两套腿部网格（hipx / hipy / knee / wheel），HL 复用 FR、HR 复用 FL，通过绕 Z 轴旋转 180° 实现。
- **碰撞体**：直接以内联几何体（box / cylinder）定义，不使用 extra collision xacro；`hipx` 无碰撞体。
- **MJCF 说明**：`M7W.xml` 已包含浮动基座、IMU 传感器（加速度计 / 陀螺仪 / 姿态四元数）、16 个电机执行器以及腿部/轮毂电机的 `armature` / `frictionloss` 参数。`scene.xml` 提供 20cm 上下台阶与箱体场景，`scene_flat.xml` 提供纯平地场景。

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

> M7W 不使用上述构建流程，其 URDF / MJCF 文件直接维护。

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
