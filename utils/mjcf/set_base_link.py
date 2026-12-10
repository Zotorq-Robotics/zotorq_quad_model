#!/usr/bin/env python3
"""
在 MJCF 文件中为 base_link 的 body 添加 <freejoint/> 并设置 pos 的 z 值。
也可添加/更新 <site name="imu" size="0.01" pos="..."/>。

用法示例：
  python set_base_link.py -m L1E.xml --base-z 0.5 --add-freejoint
  python set_base_link.py -m L1E.xml --add-imu --imu-pos "0 0 0.02" --imu-size 0.012 --in-place
"""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom
import sys

def prettify_bytes(elem):
    raw = ET.tostring(elem, encoding='utf-8')
    try:
        dom = minidom.parseString(raw)
        # 删除纯空白文本节点，避免 toprettyxml 添加多余空行
        def remove_ws(node):
            for child in list(node.childNodes):
                if child.nodeType == child.TEXT_NODE and child.nodeValue.strip() == '':
                    node.removeChild(child)
                else:
                    remove_ws(child)
        remove_ws(dom)
        return dom.toprettyxml(indent="  ").encode('utf-8')
    except Exception:
        return raw

def find_body(root, name='base_link'):
    for b in root.findall('.//body'):
        if b.get('name') == name:
            return b
    return None

def add_freejoint_and_set_z(tree, base_z, add_freejoint, add_imu=False, imu_pos="0 0 0", imu_size=0.01, force=False):
    root = tree.getroot()
    b = find_body(root, 'base_link')
    if b is None:
        raise RuntimeError('No body with name="base_link" found')

    # 设置 pos 的 z 分量
    pos = b.get('pos')
    if pos:
        parts = pos.strip().split()
        try:
            if len(parts) >= 3:
                parts[2] = format(float(base_z), '.12g')
            elif len(parts) == 2:
                parts = [parts[0], parts[1], format(float(base_z), '.12g')]
            elif len(parts) == 1:
                parts = [parts[0], '0', format(float(base_z), '.12g')]
            else:
                parts = ['0', '0', format(float(base_z), '.12g')]
        except Exception:
            parts = ['0', '0', format(float(base_z), '.12g')]
        b.set('pos', ' '.join(parts))
    else:
        b.set('pos', f"0 0 {format(float(base_z), '.12g')}")

    # 添加 freejoint（如果需要且不存在）
    if add_freejoint:
        exists = False
        for child in list(b):
            tag = child.tag.split('}')[-1]
            if tag == 'freejoint':
                exists = True
                break
        if not exists:
            # 插入为第一个子元素，保持语义清晰
            free = ET.Element('freejoint')
            b.insert(0, free)

    # 添加或更新 imu site（如果需要）
    if add_imu:
        imu_found = None
        for child in list(b):
            tag = child.tag.split('}')[-1]
            if tag == 'site' and child.get('name') == 'imu':
                imu_found = child
                break
        if imu_found is None:
            imu = ET.Element('site')
            imu.set('name', 'imu')
            imu.set('size', format(float(imu_size), '.12g'))
            imu.set('pos', imu_pos)
            # 插到 freejoint 后或作为第一个子元素
            insert_index = 0
            for i, child in enumerate(list(b)):
                if child.tag.split('}')[-1] == 'freejoint':
                    insert_index = i + 1
                    break
            b.insert(insert_index, imu)
        else:
            # 更新已存在的 imu site：修改 pos/size（受 force 控制）
            if force or imu_found.get('pos') is None:
                imu_found.set('pos', imu_pos)
            if force or imu_found.get('size') is None:
                imu_found.set('size', format(float(imu_size), '.12g'))

    return tree

def write_tree(tree, out_path):
    try:
        ET.indent(tree, space="  ")
        tree.write(str(out_path), encoding='utf-8', xml_declaration=True)
    except AttributeError:
        # fallback
        data = prettify_bytes(tree.getroot())
        out_path.write_bytes(data)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('-m', '--mjcf', required=True, type=Path, help='输入 MJCF 文件 (xml)')
    p.add_argument('--base-z', type=float, default=0.5, help='设置 base_link pos 的 z 值 (默认 0.5)')
    p.add_argument('--add-freejoint', action='store_true', help='在 base_link 下添加 <freejoint/>')
    p.add_argument('--add-imu', action='store_true', help='在 base_link 下添加或更新 <site name="imu" .../>')
    p.add_argument('--imu-pos', type=str, default="0 0 0", help='imu site 的 pos (默认 "0 0 0")')
    p.add_argument('--imu-size', type=float, default=0.01, help='imu site 的 size (默认 0.01)')
    p.add_argument('--in-place', action='store_true', help='直接覆盖输入文件')
    p.add_argument('--force', action='store_true', help='如果 pos/size 已存在，强制覆盖')
    args = p.parse_args()

    if not args.mjcf.exists():
        print("Input MJCF not found:", args.mjcf, file=sys.stderr)
        sys.exit(2)

    tree = ET.parse(str(args.mjcf))
    try:
        tree = add_freejoint_and_set_z(tree, args.base_z, args.add_freejoint,
                                       add_imu=args.add_imu, imu_pos=args.imu_pos, imu_size=args.imu_size,
                                       force=args.force)
    except RuntimeError as e:
        print("Error:", e, file=sys.stderr)
        sys.exit(3)

    out_path = args.mjcf if args.in_place else args.mjcf.with_name(args.mjcf.stem + '_base_link_fixed' + args.mjcf.suffix)
    write_tree(tree, out_path)
    print("Wrote:", out_path)

if __name__ == '__main__':
    main()