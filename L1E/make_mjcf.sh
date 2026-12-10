#!/bin/bash

SH_PATH=`realpath $0`
SH_DIR=`dirname ${SH_PATH}`

XACRO_DIR=${SH_DIR}/xacro
URDF_DIR=${SH_DIR}/urdf
MJCF_DIR=${SH_DIR}/mjcf
UTILS_DIR=${SH_DIR}/../utils

BASE_Z=0.645

FRICTIONLOSS=3.0

source "${UTILS_DIR}/mjcf/make_mjcf_utils.sh"

mkdir -p ${MJCF_DIR}

make_mjcf L1E_common
make_mjcf L1E_load
