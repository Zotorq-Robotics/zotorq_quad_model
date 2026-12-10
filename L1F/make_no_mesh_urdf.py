"""从 L1F_common.urdf 生成 no_mesh 版本（visual = collision 的 primitive，hip 不参与）。

用法:
    python make_no_mesh_urdf.py [--input urdf/L1F_common.urdf]
                                [--output urdf/L1F_common_no_mesh.urdf]
"""
import argparse
import os
import re

LINK_RE = re.compile(r'(<link name="(?P<name>[^"]+)"[^>]*>)(?P<body>.*?)(</link>)', re.S)
VISUAL_RE = re.compile(r'[ \t]*<visual>.*?</visual>\n?', re.S)
COLLISION_RE = re.compile(r'(?P<indent>[ \t]*)<collision[^>]*>.*?</collision>', re.S)


def _strip_comments(text):
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


def _active_collisions(body):
    """返回该 link 内所有**未被注释**的 <collision> 块文本（保留原缩进）。"""
    body_nc = _strip_comments(body)
    return [m.group(0) for m in COLLISION_RE.finditer(body_nc)]


def _collision_to_visual(collision_text):
    text = collision_text.replace("<collision", "<visual", 1)
    text = text.replace("</collision>", "</visual>", 1)
    return text + "\n      <material name=\"silver\"/>"


def convert(urdf_text):
    def repl(m):
        name, body = m.group("name"), m.group("body")
        is_hip = name.endswith("_hip_link")

        # 1) 去掉原本的 mesh visual（foot 本来就没有）
        body = VISUAL_RE.sub("", body)

        # 2) hip：连 collision 一起去掉（与现有 no_mesh 约定一致）
        if is_hip:
            body = re.sub(r'[ \t]*<collision[^>]*>.*?</collision>\n?', "", body, flags=re.S)

        # 3) 用 collision primitive 生成 visual，插到 link 开头
        cols = _active_collisions(body)
        if cols:
            visuals = "\n".join(
                "    " + _collision_to_visual(c).replace("\n", "\n    ")
                for c in cols)
            body = "\n" + visuals + "\n" + body.lstrip("\n")

        return m.group(1) + body + m.group(4)

    out = LINK_RE.sub(repl, urdf_text)
    return out.replace("<!-- -->\n", "").replace("    <!-- -->\n", "")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default=os.path.join(here, "urdf", "L1F_common.urdf"))
    ap.add_argument("--output", default=os.path.join(here, "urdf", "L1F_common_no_mesh.urdf"))
    args = ap.parse_args()
    out = convert(open(args.input, encoding="utf-8").read())
    open(args.output, "w", encoding="utf-8").write(out)
    print(f"[no_mesh] {args.input} -> {args.output}")


if __name__ == "__main__":
    main()
