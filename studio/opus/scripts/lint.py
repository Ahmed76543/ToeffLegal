"""Quick check before a build (0.3 s): syntax of all modules and the arguments of every K.* call against src/kit.py.   python -I scripts/lint.py"""
import ast, sys
from pathlib import Path
SRC = Path(__file__).resolve().parents[1]/'src'; bad = 0; sig = {}
for c in ast.walk(ast.parse((SRC/'kit.py').read_text(encoding='utf8'))):
    if isinstance(c, ast.ClassDef) and c.name == 'Kit':
        for f in c.body:
            if isinstance(f, ast.FunctionDef): a = [x.arg for x in f.args.args][1:]; sig[f.name] = (a, a[:len(a)-len(f.args.defaults)], f.args.vararg is not None, f.args.kwarg is not None)
for p in sorted(SRC.glob('*.py')):
    try: tree = ast.parse(p.read_text(encoding='utf8'))
    except SyntaxError as e: print(f'{p.name}:{e.lineno} {e.msg}'); bad += 1; continue
    names = {}
    for n in ast.walk(tree):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name) and n.func.value.id == 'K' and n.func.attr in sig): continue
        if any(isinstance(x, ast.Starred) for x in n.args) or any(k.arg is None for k in n.keywords): continue
        a, req, va, kw = sig[n.func.attr]; have = set(a[:len(n.args)])|{k.arg for k in n.keywords}
        miss, many, unknown = [r for r in req if r not in have], len(n.args) > len(a) and not va, [k.arg for k in n.keywords if k.arg not in a and not kw]
        if miss or many or unknown: print(f'{p.name}:{n.lineno} K.{n.func.attr}: missing {miss}, too many {many}, unknown {unknown}'); bad += 1
        if n.func.attr != 'get' and n.args and isinstance(n.args[0], ast.Constant) and n.func.attr in ('cast', 'plate', 'lathe', 'rod', 'pipe', 'hose', 'grid', 'loft', 'bolt'):
            if n.args[0].value in names: print(f'{p.name}:{n.lineno} name {n.args[0].value!r} already used in line {names[n.args[0].value]}'); bad += 1
            names[n.args[0].value] = n.lineno
print('lint ok' if not bad else f'lint: {bad} problems'); sys.exit(bool(bad))
