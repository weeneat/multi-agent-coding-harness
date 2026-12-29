import ast


def scan(text):
    symbols, imports, calls = [], set(), set()

    def visit(node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            scope = scope + "." + node.name if scope else node.name
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            if isinstance(node, ast.ClassDef):
                signature = "class " + scope
            else:
                prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
                signature = f"{prefix}def {scope}({ast.unparse(node.args)})"
                if node.returns:
                    signature += " -> " + ast.unparse(node.returns)
            symbols.append((start, node.end_lineno, signature))
        elif isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = "." * node.level + (node.module or "")
            if node.module:
                imports.add(base)
            else:
                imports.update(base + alias.name for alias in node.names)
        elif isinstance(node, ast.Call):
            calls.add((scope, ast.unparse(node.func)))
        for child in ast.iter_child_nodes(node):
            visit(child, scope)

    visit(ast.parse(text), "")
    return symbols, imports, calls


def index(root):
    from collections import Counter
    from ..sandbox import git

    records, degree = {}, Counter()
    paths = git(root, "ls-files", "-z", "--", "*.py").split("\0")
    for path in filter(None, paths):
        file = root / path
        if file.resolve() != file or not file.is_file():
            continue
        try:
            records[path] = scan(file.read_text())
        except (SyntaxError, UnicodeError, RecursionError):
            records[path] = ([], set(), set())
        package = path.split("/")[:-1]
        for target in records[path][1]:
            name = target.lstrip(".")
            level = len(target) - len(name)
            if level:
                name = ".".join(package[:len(package) + 1 - level] + [name])
            degree[name] += 1

    def rank(path):
        module = path[:-3].replace("/", ".").removesuffix(".__init__")
        return -degree[module], path

    return {path: records[path] for path in sorted(records, key=rank)}


def repo_map(records, budget=1499):
    rows = []
    for path, (symbols, _, _) in records.items():
        for start, end, signature in [(0, 0, "module"), *symbols]:
            row = f"{path}:{start}-{end} {signature}\n"
            size = len(row.encode())
            if size <= budget:
                rows.append(row)
                budget -= size
    return "".join(rows)


def slices(root, records, plan):
    if not isinstance(plan, dict) or not 1 <= len(plan) <= 3:
        raise ValueError("plan must map 1–3 paths to start lines")
    selected = {}
    for path, start in plan.items():
        if path not in records or type(start) is not int:
            raise ValueError(f"unknown source or invalid line: {path}")
        lines = (root / path).read_text().splitlines(True)
        ends = {i: j for i, j, _ in records[path][0]}
        if start == 0:
            block = lines[:80]
        elif start in ends:
            block = lines[start - 1:ends[start]]
        else:
            raise ValueError(f"{path}:{start} is not a definition")
        selected[path] = "".join(block).encode()[:4096].decode(errors="ignore")
    return selected
