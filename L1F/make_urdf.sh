#!/bin/bash
#
# 生成 L1F 的全部 URDF（精细 / 简化碰撞体两套），可选继续构建 MJCF。
#
# 输出:
#   urdf/L1F_common.urdf                  精细碰撞 + mesh visual  -> gazebo / MuJoCo compile
#   urdf/L1F_load.urdf                    精细碰撞 + mesh visual  -> 同上（带负载）
#   urdf/L1F_common_simple_collision.urdf 简化碰撞 + mesh visual  -> 可视化对比用
#   urdf/L1F_load_simple_collision.urdf
#   urdf/L1F_common_no_mesh.urdf          简化碰撞 + primitive visual -> Isaac Gym 训练
#   urdf/L1F_load_no_mesh.urdf
#
# 用法:
#   bash make_urdf.sh           # 只生成 6 个 URDF
#   bash make_urdf.sh --mjcf    # 再调用 make_mjcf.sh 构建 MJCF（用精细碰撞体）
#
# 依赖: ROS 的 xacro（source /opt/ros/noetic/setup.bash）；构建 MJCF 还需要 MuJoCo 的 compile
#
set -e

SH_PATH=`realpath $0`
SH_DIR=`dirname ${SH_PATH}`

XACRO_DIR=${SH_DIR}/xacro
URDF_DIR=${SH_DIR}/urdf

mkdir -p ${URDF_DIR}

gen_urdf() {  # gen_urdf <xacro 文件> <输出 urdf> <collision_variant>
    echo "  $(basename "$1") [collision=$3] -> $(basename "$2")"
    xacro "$1" collision_variant:="$3" > "$2"
}

echo "=== 1/3 精细碰撞体 + mesh visual（sim2sim: gazebo / MuJoCo）==="
gen_urdf ${XACRO_DIR}/urdf/L1F.common.urdf.xacro ${URDF_DIR}/L1F_common.urdf detailed
gen_urdf ${XACRO_DIR}/urdf/L1F.load.urdf.xacro   ${URDF_DIR}/L1F_load.urdf   detailed

echo "=== 2/3 简化碰撞体 + mesh visual（用于对比 visual mesh 与碰撞体）==="
gen_urdf ${XACRO_DIR}/urdf/L1F.common.urdf.xacro ${URDF_DIR}/L1F_common_simple_collision.urdf simplified
gen_urdf ${XACRO_DIR}/urdf/L1F.load.urdf.xacro   ${URDF_DIR}/L1F_load_simple_collision.urdf   simplified

echo "=== 3/3 简化碰撞体 + primitive visual（Isaac Gym 训练用）==="
python3 ${SH_DIR}/make_no_mesh_urdf.py \
    --input  ${URDF_DIR}/L1F_common_simple_collision.urdf \
    --output ${URDF_DIR}/L1F_common_no_mesh.urdf
python3 ${SH_DIR}/make_no_mesh_urdf.py \
    --input  ${URDF_DIR}/L1F_load_simple_collision.urdf \
    --output ${URDF_DIR}/L1F_load_no_mesh.urdf

if [ "$1" = "--mjcf" ]; then
    echo "=== 构建 MJCF（基于精细碰撞体；stairs 变体 include ground，会自动跟随）==="
    bash ${SH_DIR}/make_mjcf.sh
fi
