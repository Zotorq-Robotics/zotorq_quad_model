#!/usr/bin/env python3
"""
将 URDF 中 <joint>/<dynamics .../> 的属性复制到 MJCF 中对应 <joint name="..."> 的属性上。

用法示例：
  python set_joint_dynamics.py --urdf L1E.urdf --mjcf L1E.xml
"""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom
import sys

def prettify_bytes(root):
    raw = ET.tostring(root, encoding='utf-8')
    try:
        dom = minidom.parseString(raw)
        # remove empty text nodes to avoid extra blank lines
        def rm_ws(node):
            for child in list(node.childNodes):
                if child.nodeType == child.TEXT_NODE and child.nodeValue.strip() == '':
                    node.removeChild(child)
                else:
                    rm_ws(child)
        rm_ws(dom)
        return dom.toprettyxml(indent="  ").encode('utf-8')
    except Exception:
        return raw

def parse_urdf_dynamics(urdf_path: Path):
    tree = ET.parse(str(urdf_path))
    root = tree.getroot()
    joints = {}
    for j in root.findall('.//joint'):
        name = j.get('name')
        if not name:
            continue
        dyn = j.find('dynamics')
        if dyn is None:
            # try namespaced (some URDFs may use namespace)
            dyn = None
            for child in j:
                if child.tag.endswith('dynamics'):
                    dyn = child
                    break
        if dyn is None:
            continue
        attrs = {k: v for k, v in dyn.attrib.items()}
        if attrs:
            joints[name] = attrs
    return joints

def apply_to_mjcf(mjcf_path: Path, dynamics_map, joints_dyn, force=False, frictionloss=0.0):
    tree = ET.parse(str(mjcf_path))
    root = tree.getroot()
    changed = 0
    for joint in root.findall('.//joint'):
        name = joint.get('name')
        if not name or name not in joints_dyn:
            continue
        joint.set("frictionloss", format(frictionloss, '.12g'))
        joint.attrib.pop('actuatorfrcrange', None)
        dyn = joints_dyn[name]
        for src_key, target_attr in dynamics_map.items():
            if src_key in dyn:
                if joint.get(target_attr) is None or force:
                    joint.set(target_attr, dyn[src_key])
                    changed += 1
    return tree, changed

def main():
    p = argparse.ArgumentParser()
    p.add_argument('-u', '--urdf', required=True, type=Path, help='URDF file (robot .urdf)')
    p.add_argument('-m', '--mjcf', required=True, type=Path, help='MJCF file (xml)')
    p.add_argument("--in-place", action="store_true", help="overwrite the input file (default writes *_dynamics.xml)")
    p.add_argument('--force', action='store_true', help='覆盖已有属性')
    p.add_argument('--damping-target', default='damping', help='URDF damping 对应的 MJCF 属性名 (默认 damping)')
    p.add_argument('--armature-target', default='armature', help='URDF armature 对应的 MJCF 属性名 (默认 armature)')
    p.add_argument('--frictionloss', type=float, default=0.0, help='MJCF frictionloss 大小')
    args = p.parse_args()

    if not args.urdf.exists() or not args.mjcf.exists():
        print("输入文件不存在", file=sys.stderr)
        sys.exit(2)

    joints_dyn = parse_urdf_dynamics(args.urdf)
    if not joints_dyn:
        print("未在 URDF 中找到任何 joint/dynamics 信息，退出。")
        sys.exit(0)

    mapping = {
        # damping似乎在compile时可以从urdf复制到mjcf中，可能不需要手动操作？
        'damping': args.damping_target, 
        'armature': args.armature_target,
    }

    tree, changed = apply_to_mjcf(args.mjcf, mapping, joints_dyn, force=args.force, frictionloss=args.frictionloss)
    out_path = args.mjcf if args.in_place else args.mjcf.with_name(args.mjcf.stem + '_dynamics' + args.mjcf.suffix)
    # pretty write
    try:
        ET.indent(tree, space="  ")
        tree.write(str(out_path), encoding='utf-8', xml_declaration=True)
    except AttributeError:
        # fallback
        data = prettify_bytes(tree.getroot())
        out_path.write_bytes(data)
    print(f"Applied dynamics from URDF ({len(joints_dyn)} joints) -> MJCF, changed attrs: {changed}")
    print("Wrote:", out_path)

if __name__ == '__main__':
    main()