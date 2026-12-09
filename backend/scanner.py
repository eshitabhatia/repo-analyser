import os  # Built-in Python module for walking folders and handling file paths

IGNORE_DIRS = {
    ".git", "node_modules", "venv", ".venv", "__pycache__",
    "dist", "build", ".next", ".nuxt", "target", "vendor",
    "coverage", ".idea", ".vscode", "out"
}

# Maps file extensions (lowercase) to clean language names for the frontend UI.
# Covers top GitHub languages across Web, Mobile, Systems, Backend, Data, and Scripting.
LANGS = {
    # Python & Data
    ".py": "python",
    ".pyw": "python",
    ".pyx": "python",
    ".r": "r",
    ".jl": "julia",

    # JavaScript / TypeScript / Web
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    ".vue": "vue",
    ".svelte": "svelte",
    ".astro": "astro",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".sass": "scss",
    ".less": "less",

    # Systems & Compiled
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    ".hxx": "cpp",
    ".rs": "rust",
    ".go": "go",
    ".zig": "zig",

    # JVM & Enterprise
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".scala": "scala",
    ".groovy": "groovy",
    ".cs": "csharp",
    ".fs": "fsharp",
    ".vb": "vbnet",

    # Mobile
    ".swift": "swift",
    ".m": "objective-c",
    ".mm": "objective-c",
    ".dart": "dart",

    # Backend & Scripting
    ".rb": "ruby",
    ".php": "php",
    ".pl": "perl",
    ".pm": "perl",
    ".lua": "lua",
    ".ex": "elixir",
    ".exs": "elixir",
    ".erl": "erlang",
    ".hs": "haskell",
    ".clj": "clojure",
    ".cljs": "clojure",

    # Shell, Database & Infrastructure
    ".sh": "shell",
    ".bash": "shell",
    ".zsh": "shell",
    ".ps1": "powershell",
    ".sql": "sql",
    ".graphql": "graphql",
    ".gql": "graphql",
    ".proto": "protobuf",
    ".tf": "terraform",
    ".sol": "solidity",
}


def count_loc(path):
    """Count non-blank lines in a file (Lines of Code)."""
    try:
        # encoding="utf-8" + errors="ignore" prevents crashes on weird binary characters
        with open(path, encoding="utf-8", errors="ignore") as f:
            # line.strip() removes spaces/newlines. If anything is left, it's truthy (adds 1).
            return sum(1 for line in f if line.strip())
    except OSError:
        # If a file is locked, broken, or unreadable, safely return 0 instead of crashing
        return 0


def scan_repo(root):
    """Walk the repo folder and return a list of node dicts: {"id", "loc", "lang"}."""
    files = []

    # os.walk visits every folder inside `root`, one folder at a time
    for dirpath, dirnames, filenames in os.walk(root):
        # PRUNING: Modify `dirnames` IN-PLACE using [:] so os.walk skips ignored folders
        # completely instead of wasting time opening them.
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

        for name in filenames:
            # Split "scanner.py" into ("scanner", ".py"), grab index [1], and lowercase it
            ext = os.path.splitext(name)[1].lower()

            # Skip files we don't care about (like .md, .json, .png)
            if ext not in LANGS:
                continue

            # Build full disk path (e.g., "../backend/scanner.py") to open the file
            full = os.path.join(dirpath, name)

            # Create a clean relative ID (e.g., "backend/scanner.py") from the repo root.
            # Replace Windows backslashes "\" with "/" so IDs match across Windows & Mac/Linux.
            rel = os.path.relpath(full, root).replace("\\", "/")

            # Count lines of code and save this file's record
            loc = count_loc(full)
            files.append({"id": rel, "loc": loc, "lang": LANGS[ext]})

    return files


# This block ONLY runs when you execute `python scanner.py` directly.
# When Day 4's `analyzer.py` imports `scan_repo`, this test block will NOT run.
if __name__ == "__main__":
    # ".." means one folder up from `backend/` (the main `repo-analyser/` root)
    result = scan_repo("..")

    # Sort files from largest LoC to smallest LoC
    result.sort(key=lambda f: f["loc"], reverse=True)

    # Print the top 5 largest code files
    for f in result[:5]:
        print(f["loc"], f["id"], f["lang"])