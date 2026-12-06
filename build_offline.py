# -*- coding: utf-8 -*-
"""把 three.js + addons 内联进 index.html，生成完全离线的单文件版本。"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\GitHub\Figura"
SRC = os.path.join(BASE, "index.html")
OUT = os.path.join(BASE, "index.offline.html")


def read(p):
    return io.open(p, encoding="utf-8").read()


def strip_imports(code):
    code = re.sub(r"^\s*import\s+[\s\S]*?from\s+['\"][^'\"]+['\"];\s*$", "", code, flags=re.M)
    code = re.sub(r"^\s*import\s+['\"][^'\"]+['\"];\s*$", "", code, flags=re.M)
    return code


three = read(os.path.join(BASE, "lib", "three.module.js"))
stl = strip_imports(read(os.path.join(BASE, "lib", "addons", "loaders", "STLLoader.js"))).replace("export { STLLoader };", "")
obj = strip_imports(read(os.path.join(BASE, "lib", "addons", "loaders", "OBJLoader.js"))).replace("export { OBJLoader };", "")
orb = strip_imports(read(os.path.join(BASE, "lib", "addons", "controls", "OrbitControls.js"))).replace("export { OrbitControls };", "")

# three 的 export 列表 -> THREE 命名空间
m = re.search(r"export\s*\{([^}]*)\};?\s*$", three, re.S)
if not m:
    raise SystemExit("找不到 three.js 的 export 语句")

pairs = []
for item in m.group(1).split(","):
    item = item.strip()
    if not item:
        continue
    if " as " in item:
        a, b = [x.strip() for x in item.split(" as ")]
        pairs.append((b, a))
    else:
        pairs.append((item, item))

alias_lines = [f"const __T{i} = {orig};" for i, (_, orig) in enumerate(pairs)]
ns = "const THREE = {" + ", ".join(f"{name}: __T{i}" for i, (name, _) in enumerate(pairs)) + "};"
three_body = three[: m.start()] + "\n".join(alias_lines) + "\n" + ns + "\n"


def wrap(name, code):
    """每个 addon 独立作用域，避免内部临时变量与 three 撞名。"""
    return "const " + name + " = (function(){\n" + code + "\nreturn " + name + ";\n})();\n"


page = read(SRC)
m2 = re.search(r'<script type="module">(.*?)</script>', page, re.S)
if not m2:
    raise SystemExit("找不到应用的 module 脚本")
app = strip_imports(m2.group(1))

bundle = "\n".join([
    "/* ---- three.js r160 (inlined) ---- */",
    three_body,
    "/* ---- STLLoader ---- */",
    wrap("STLLoader", stl),
    "/* ---- OBJLoader ---- */",
    wrap("OBJLoader", obj),
    "/* ---- OrbitControls ---- */",
    wrap("OrbitControls", orb),
    "/* ---- Figura app ---- */",
    app,
])

new_page = page[: m2.start(1)] + "\n" + bundle + "\n" + page[m2.end(1):]
new_page = re.sub(r'<script type="importmap">[\s\S]*?</script>\s*', "", new_page, count=1)

io.open(OUT, "w", encoding="utf-8", newline="").write(new_page)
print("生成:", OUT, "|", round(os.path.getsize(OUT) / 1024, 1), "KB")
