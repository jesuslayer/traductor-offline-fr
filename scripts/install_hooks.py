#!/usr/bin/env python3
"""Instala privacy_check.py como hook pre-commit de git."""

from pathlib import Path
import subprocess

raiz = Path(subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip())
hook = raiz / ".git" / "hooks" / "pre-commit"
hook.write_text('#!/bin/sh\nexec python scripts/privacy_check.py\n', encoding="utf-8", newline="\n")
hook.chmod(0o755)
print(f"Hook instalado: {hook.relative_to(raiz)}")
