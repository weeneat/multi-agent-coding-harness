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
