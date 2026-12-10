#!/bin/bash
# 由 urdf/L1F_common.urdf / L1F_load.urdf（精细碰撞体）构建 mjcf/。
# 失败即中止（避免生成非法的 xml 却继续跑后续步骤）。
set -e

SH_PATH=`realpath $0`
SH_DIR=`dirname ${SH_PATH}`

XACRO_DIR=${SH_DIR}/xacro
URDF_DIR=${SH_DIR}/urdf
MJCF_DIR=${SH_DIR}/mjcf
UTILS_DIR=${SH_DIR}/../utils

BASE_Z=0.655

FRICTIONLOSS=3.0

source "${UTILS_DIR}/mjcf/make_mjcf_utils.sh"

mkdir -p ${MJCF_DIR}

make_mjcf L1F_common
make_mjcf L1F_load
