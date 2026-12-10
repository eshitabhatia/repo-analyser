import ast  # Built-in Python module that turns Python code into a syntax tree
import re   # Built-in Regular Expressions module for matching JS/TS import text

# Regex pattern to capture module paths inside quotes for JavaScript & TypeScript.
# Matches:
#   import React from "react"
#   import { useState, useEffect } from 'react'
#   import "./styles.css"
#   const api = require("./api")

JS_IMPORT_RE = re.compile(
    r"""(?:import\s+(?:[\s\S]*?\s+from\s+)?|require\s*\(\s*)['"]([^'"]+)['"]"""
)

def find_python_imports(source):
    """Parse Python source code with AST and return raw imported module strings."""
    try:
        # Turn the raw text string into a tree of Python syntax objects
        tree = ast.parse(source)
    except SyntaxError:
        # If a repo has a broken Python file, skip it safely instead of crashing
        return []

    imports = []

    # ast.walk visits every single syntax piece (functions, loops, imports) in the file
    for node in ast.walk(tree):
        # Case 1: Standard import -> e.g. `import os` or `import os, sys`
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)

        # Case 2: From-import -> e.g. `from scanner import scan_repo` or `from . import utils`
        elif isinstance(node, ast.ImportFrom):
            # node.level is the number of leading dots (0 for absolute, 1 for '.', 2 for '..')
            dots = "." * node.level
            # node.module is None when writing `from . import utils`, so `or ""` avoids None
            module = node.module or ""
            imports.append(f"{dots}{module}")

    return imports


def find_js_imports(source):
    """Extract module paths from JS/TS import and require statements."""
    # findall returns only the captured group inside ([^'"]+)
    return JS_IMPORT_RE.findall(source)


def find_imports(path, lang):
    """Read a file from disk and route it to the right import parser."""
    try:
        with open(path, encoding="utf-8", errors="ignore") as f:
            source = f.read()
    except OSError:
        # Return empty list if the file cannot be opened
        return []

    if lang == "python":
        return find_python_imports(source)
    if lang in ("javascript", "typescript"):
        return find_js_imports(source)

    # Other languages (Rust, Go, C++, etc.) return no edges yet, which is safe
    return []


# Test block: only runs when executing `python analyzer.py` directly
if __name__ == "__main__":
    print("scanner.py imports:", find_imports("scanner.py", "python"))
    print("analyzer.py imports:", find_imports("analyzer.py", "python"))