#!/usr/bin/env python3
"""
将 MJCF 文件中非 mesh 的 geom 设为指定 group(默认 3), mesh geom 设为另一个 group(默认 1)
用法示例：
  python set_geom_group.py L1E.xml
  python set_geom_group.py L1E.xml --other-group 3 --mesh-group 1 --force
"""
import argparse
import xml.etree.ElementTree as ET
from xml.dom import minidom
from pathlib import Path
import sys

def prettify(xml_str: bytes) -> str:
    dom = minidom.parseString(xml_str)
    # 删除纯空白的文本节点，避免 toprettyxml 产生多余空行
    def remove_whitespace_nodes(node):
        for child in list(node.childNodes):
            if child.nodeType == child.TEXT_NODE and child.nodeValue.strip() == '':
                node.removeChild(child)
            else:
                remove_whitespace_nodes(child)
    remove_whitespace_nodes(dom)
    return dom.toprettyxml(indent="  ")

def process_file(path: Path, mesh_group: int, other_group: int, force: bool, in_place: bool):
    tree = ET.parse(str(path))
    root = tree.getroot()

    changed = 0
    mesh_count = 0
    other_count = 0
    for geom in root.findall('.//geom'):
        is_mesh = ('mesh' in geom.attrib) or (geom.get('type') == 'mesh')
        target = mesh_group if is_mesh else other_group
        if is_mesh:
            mesh_count += 1
        else:
            other_count += 1

        if geom.get('group') is None or force:
            geom.set('group', str(target))
            changed += 1

    out_path = path if in_place else path.with_name(path.stem + '_group_fixed' + path.suffix)
    # write with XML declaration and pretty printing
    raw = ET.tostring(root, encoding='utf-8', xml_declaration=True)
    pretty = prettify(raw).encode('utf-8')
    out_path.write_bytes(pretty)

    print(f"Processed: {path}")
    print(f"  mesh geoms: {mesh_count}, other geoms: {other_count}, changed: {changed}")
    print(f"  output -> {out_path}")

def main():
    p = argparse.ArgumentParser(description="Set geom group for mesh vs non-mesh geoms in a MJCF file.")
    p.add_argument("input", type=Path, help="Input MJCF XML file (e.g. L1E.xml)")
    p.add_argument("--mesh-group", type=int, default=1, help="group id to assign to mesh geoms (default 1)")
    p.add_argument("--other-group", type=int, default=3, help="group id to assign to non-mesh geoms (default 3)")
    p.add_argument("--force", action="store_true", help="overwrite existing group attributes")
    p.add_argument("--in-place", action="store_true", help="overwrite the input file (default writes *_grouped.xml)")
    args = p.parse_args()

    if not args.input.exists():
        print("Input file not found:", args.input, file=sys.stderr)
        sys.exit(2)
    process_file(args.input, args.mesh_group, args.other_group, args.force, args.in_place)

if __name__ == "__main__":
    main()