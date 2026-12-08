#!/usr/bin/env python3
"""apply_doc.py — 把一个文档文件（含 frontmatter）apply 到 cored。
用法: apply_doc.py <file.md|file.yaml> [fieldManager]
环境: CORED_ADDR (默认 http://10.10.32.200:31671), CORED_USER (默认 global/admin)
"""
import json, os, re, sys, urllib.request

ADDR = os.environ.get("CORED_ADDR", "http://10.10.32.200:31671")
USER = os.environ.get("CORED_USER", "global/admin")

def parse(path):
    text = open(path).read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta, body = {}, text
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = text[m.end():]
    return meta, body

def yaml_simple(body):
    """尝试解析 system.yaml 式简单 frontmatter → 元数据 dict"""
    meta = {}
    cur = None  # 顶层键（如 metadata）——支持嵌套 metadata: 下的缩进键
    for line in body.splitlines():
        m = re.match(r"^(\w+):\s*(\S+)\s*$", line)
        if m:
            meta[m.group(1)] = m.group(2); cur = m.group(1) if not m.group(2) else None
            continue
        m = re.match(r"^(\w+):\s*$", line)
        if m:
            cur = m.group(1); continue
        m = re.match(r"^\s+(\w+):\s*(\S+)\s*$", line)
        if m and cur and cur not in meta:
            meta[m.group(1)] = m.group(2)
    return meta

def apply(kind, scope, name, content, fm="agent-install", reason="agent/install"):
    payload = {"kind": kind, "scope": scope, "name": name, "content": content,
               "fieldManager": fm, "reasonRef": reason,
               "subject": {"user": USER, "roles": ["global/admin"], "groups": ["global/admin"]}}
    req = urllib.request.Request(f"{ADDR}/v1/apply", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        r = urllib.request.urlopen(req, timeout=20)
        print(f"OK  {kind}/{scope}/{name}: {r.read().decode()[:160]}")
        return 0
    except urllib.error.HTTPError as e:
        print(f"ERR {kind}/{scope}/{name}: {e.code} {e.read().decode()[:300]}")
        return 1

def main():
    path = sys.argv[1]
    fm = sys.argv[2] if len(sys.argv) > 2 else "agent-install"
    meta, body = parse(path)
    if body.lstrip().startswith("apiVersion:"):
        meta = yaml_simple(body)
    kind = meta.get("docType") or meta.get("kind")
    scope = meta.get("scope") or (meta.get("ownerRefs", "").split("name:")[-1].strip("{} ]") or "global")
    name = meta.get("name") or os.path.splitext(os.path.basename(path))[0]
    if not kind:
        print("no docType/kind in", path); return 2
    sys.exit(apply(kind, scope, name, open(path).read(), fm))

if __name__ == "__main__":
    main()
