#!/bin/bash

SH_PATH=`realpath $0`
SH_DIR=`dirname ${SH_PATH}`

XACRO_DIR=${SH_DIR}/xacro
URDF_DIR=${SH_DIR}/urdf

mkdir -p ${URDF_DIR}

xacro ${XACRO_DIR}/urdf/L1E.common.urdf.xacro > ${URDF_DIR}/L1E_common.urdf
xacro ${XACRO_DIR}/urdf/L1E.load.urdf.xacro > ${URDF_DIR}/L1E_load.urdf
