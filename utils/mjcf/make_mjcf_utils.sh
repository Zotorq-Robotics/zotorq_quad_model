
make_mjcf() {
  local robot="$1"
  echo "=== 开始 ${robot} mjcf 构建 ==="

  rm -f ${MJCF_DIR}/${robot}.xml   # compile 对已存在文件会交互式询问，先删掉保证非交互
  compile ${URDF_DIR}/${robot}.urdf ${MJCF_DIR}/${robot}.xml

  # MuJoCo >= 3.x 的 compile 输出里已经带 autolimits="true"，
  # 无条件 sed 会产生重复属性导致 XML 非法，这里只在不含该属性时补
  if ! grep -q 'autolimits' ${MJCF_DIR}/${robot}.xml; then
    sed -i 's/<compiler\([^>]*\)\/>/<compiler\1 autolimits="true"\/>/' ${MJCF_DIR}/${robot}.xml
  fi

  # 给base_link添加freejoint标签
  # 以及设置机身初始高度
  python ${UTILS_DIR}/mjcf/set_base_link.py \
    -m ${MJCF_DIR}/${robot}.xml \
    --base-z ${BASE_Z} \
    --add-freejoint \
    --add-imu \
    --in-place

  # 设置geom的可见组
  # 使碰撞体默认不可见
  python ${UTILS_DIR}/mjcf/set_geom_group.py \
    ${MJCF_DIR}/${robot}.xml \
    --in-place

  # 将urdf中joint的阻尼属性复制到mjcf中
  # urdf中friction属性跟mjcf中frictionloss属性不一定一致
  # 因此使用参数传递frictionloss
  python ${UTILS_DIR}/mjcf/set_joint_dynamics.py \
    -u ${URDF_DIR}/${robot}.urdf \
    -m ${MJCF_DIR}/${robot}.xml \
    --frictionloss ${FRICTIONLOSS} \
    --in-place

  # 生成描述电机actuator和sensor的mjcf
  xacro ${XACRO_DIR}/mjcf/actuator_sensor.mjcf.xacro \
    mjcf_file:=${robot}.xml \
    > ${MJCF_DIR}/${robot}_actuator_sensor.xml

  # 生成带地面的mjcf
  xacro ${XACRO_DIR}/mjcf/ground.mjcf.xacro \
    actuator_sensor_mjcf_file:=${robot}_actuator_sensor.xml \
    > ${MJCF_DIR}/${robot}_ground.xml

  echo "=== 已完成 ${robot} mjcf 构建 ==="
}