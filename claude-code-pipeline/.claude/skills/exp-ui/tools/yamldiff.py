# Compares two Unity YAML files (prefab / scene) by hierarchy path instead of fileID: prints what changed per node and
# component, with fileID references rewritten as the path they point to. Usage: yamldiff.py <before> <after>
import re
import sys

CLASS = {'1': 'GameObject', '4': 'Transform', '224': 'RectTransform', '114': 'MonoBehaviour', '222': 'CanvasRenderer',
         '1001': 'PrefabInstance', '223': 'Canvas', '225': 'CanvasGroup'}
SCRIPTS = {}


def load_scripts():
    import glob, os
    for meta in glob.glob('Assets/_Project/**/*.cs.meta', recursive=True) + glob.glob('Assets/_Framework/**/*.cs.meta', recursive=True) + glob.glob('Library/PackageCache/com.unity.ugui*/**/*.cs.meta', recursive=True) + glob.glob('Library/PackageCache/com.unity.textmeshpro*/**/*.cs.meta', recursive=True):
        try:
            g = re.search(r'guid: ([0-9a-f]+)', open(meta, encoding='utf-8').read()).group(1)
            SCRIPTS[g] = os.path.basename(meta)[:-8]
        except Exception:
            pass


def parse(path):
    text = open(path, encoding='utf-8').read()
    docs = {}
    for chunk in re.split(r'\n(?=--- !u!)', text):
        m = re.match(r'--- !u!(\d+) &(-?\d+)( stripped)?', chunk)
        if m:
            docs[m.group(2)] = (m.group(1), chunk.split('\n', 2)[2] if chunk.count('\n') >= 2 else '', bool(m.group(3)))
    names, go_of, father, comps = {}, {}, {}, {}
    for fid, (cls, body, stripped) in docs.items():
        if cls == '1':
            n = re.search(r'm_Name: (.*)', body)
            names[fid] = n.group(1) if n else '?'
        g = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', body)
        if g:
            go_of[fid] = g.group(1)
        if cls in ('4', '224'):
            f = re.search(r'm_Father: \{fileID: (-?\d+)\}', body)
            father[fid] = f.group(1) if f else '0'
    tf_of_go = {go: fid for fid, go in go_of.items() if docs[fid][0] in ('4', '224')}

    def go_path(go):
        parts = []
        seen = 0
        while go and go in names and seen < 50:
            parts.append(names[go])
            tf = tf_of_go.get(go)
            p = father.get(tf, '0') if tf else '0'
            go = go_of.get(p)
            seen += 1
        return '/'.join(reversed(parts))

    def ref_name(fid):
        if fid == '0':
            return 'null'
        if fid not in docs:
            return 'ext'
        cls = docs[fid][0]
        go = fid if cls == '1' else go_of.get(fid)
        return go_path(go) + ('' if cls == '1' else '.' + kind(fid)) if go else CLASS.get(cls, cls)

    def kind(fid):
        cls, body, _ = docs[fid]
        if cls == '114':
            s = re.search(r'm_Script: \{fileID: \d+, guid: ([0-9a-f]+)', body)
            return SCRIPTS.get(s.group(1), s.group(1)[:8]) if s else 'MonoBehaviour'
        return CLASS.get(cls, 'cls' + cls)

    out = {}
    for fid, (cls, body, stripped) in docs.items():
        if stripped:
            continue
        if cls == '1001':
            key = 'PrefabInstance ' + str(len([k for k in out if k.startswith('PrefabInstance')]))
        else:
            go = fid if cls == '1' else go_of.get(fid)
            key = (go_path(go) if go else '?') + ' :: ' + kind(fid)
        lines = []
        for line in body.split('\n'):
            if re.search(r'^\s*(m_ObjectHideFlags|m_CorrespondingSourceObject|m_PrefabInstance|m_PrefabAsset|m_GameObject|m_Father|m_Children|- component|serializedVersion)', line):
                continue
            line = re.sub(r'\{fileID: (-?\d+)\}', lambda m: '{' + ref_name(m.group(1)) + '}', line)
            line = re.sub(r'\{fileID: (-?\d+), guid: ([0-9a-f]+), type: \d+\}', lambda m: '{asset ' + m.group(2)[:8] + '/' + m.group(1) + '}', line)
            lines.append(line.rstrip())
        out[key] = lines
    return out


def main():
    load_scripts()
    a, b = parse(sys.argv[1]), parse(sys.argv[2])
    for key in sorted(set(a) | set(b)):
        if key not in a:
            print('+ NEW ' + key)
            continue
        if key not in b:
            print('- GONE ' + key)
            continue
        la, lb = a[key], b[key]
        if la == lb:
            continue
        sa, sb = set(la), set(lb)
        removed = [l for l in la if l not in sb]
        added = [l for l in lb if l not in sa]
        if not removed and not added:
            continue
        print('~ ' + key)
        for l in removed[:12]:
            print('    - ' + l.strip()[:160])
        for l in added[:12]:
            print('    + ' + l.strip()[:160])


main()
