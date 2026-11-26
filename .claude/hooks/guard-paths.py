#!/usr/bin/env python3
"""PreToolUse hook for the developer and qa agents: blocks writes outside each role's folders.

Usage: guard-paths.py developer|qa  (reads the hook JSON on stdin; exit 2 blocks the tool call)
"""
import json
import os
import re
import sys

REPO = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", ".."))

# Folders (relative to the repo) where each role may write
ALLOWED = {
    "developer": ["Parrot Status", "Parrot Status.xcodeproj"],
    "qa": ["Parrot StatusTests", "qa"],
}
# Outside the repo, only temporary files
ALLOWED_OUTSIDE = ["/tmp", "/private/tmp", "/private/var/folders"]

# Path fragments that, in a Bash command that writes, point at the other role's folders
FORBIDDEN_IN_BASH = {
    "developer": [r"Parrot\\? StatusTests", r"(^|[\s\"'/])qa/"],
    "qa": [r"Parrot\\? Status/", r"Parrot\\? Status\.xcodeproj/"],
}
WRITE_COMMAND = re.compile(
    r"sed\s+(-[a-zA-Z]*\s+)*-i|perl\s+-[a-zA-Z]*i|\btee\b|\bcp\b|\bmv\b|\brm\b|\btouch\b"
    r"|\bmkdir\b|\bln\b|\bditto\b|\bpatch\b|(^|[^0-9&])>{1,2}\s*[^&\s]"
)
# Git changes are made by the main session, not by the agents
GIT_WRITE = re.compile(r"\bgit\s+(commit|merge|push|rebase|reset|checkout|switch|restore|stash|apply|rm|mv|tag|branch)\b")


def block(message):
    print(message, file=sys.stderr)
    sys.exit(2)


def inside(path, base):
    return path == base or path.startswith(base + os.sep)


def check_path(role, path, cwd):
    full = os.path.realpath(os.path.join(cwd, os.path.expanduser(path)))
    if inside(full, REPO):
        if any(inside(full, os.path.join(REPO, folder)) for folder in ALLOWED[role]):
            return
        block(f"{role}: no puedes escribir en {os.path.relpath(full, REPO)}. "
              f"Solo en: {', '.join(ALLOWED[role])}/. Si hace falta un cambio ahí, dilo en tu informe.")
    if not any(inside(full, base) for base in ALLOWED_OUTSIDE):
        block(f"{role}: no puedes escribir fuera del repo ({full}), salvo ficheros temporales en /tmp.")


def check_bash(role, command):
    if GIT_WRITE.search(command):
        block(f"{role}: los commits, ramas y merges los hace la sesión principal. Deja los cambios sin commit.")
    if WRITE_COMMAND.search(command) and any(re.search(p, command) for p in FORBIDDEN_IN_BASH[role]):
        block(f"{role}: este comando parece escribir en carpetas que no son tuyas "
              f"(solo {', '.join(ALLOWED[role])}/). Para leer, usa Read o un comando sin redirecciones.")


def main():
    role = sys.argv[1] if len(sys.argv) > 1 else ""
    if role not in ALLOWED:
        block(f"guard-paths.py: rol desconocido '{role}'")
    data = json.load(sys.stdin)
    tool = data.get("tool_name", "")
    tool_input = data.get("tool_input", {}) or {}
    cwd = data.get("cwd") or os.getcwd()
    if tool == "Bash":
        check_bash(role, tool_input.get("command", ""))
    else:
        path = tool_input.get("file_path") or tool_input.get("notebook_path")
        if path:
            check_path(role, path, cwd)


if __name__ == "__main__":
    main()
