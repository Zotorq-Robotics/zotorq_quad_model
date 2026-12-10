#!/bin/bash

SH_PATH=`realpath $0`
SH_DIR=`dirname ${SH_PATH}`

XACRO_DIR=${SH_DIR}/xacro
URDF_DIR=${SH_DIR}/urdf

mkdir -p ${URDF_DIR}

xacro ${XACRO_DIR}/urdf/M6.common.urdf.xacro > ${URDF_DIR}/M6_common.urdf
xacro ${XACRO_DIR}/urdf/M6.load.urdf.xacro > ${URDF_DIR}/M6_load.urdf
