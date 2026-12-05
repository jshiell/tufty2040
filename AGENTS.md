# Tufty 2040 Christmas scene

`christmas.py` runs on the board under Pimoroni MicroPython. It must stay a single file and import
nothing CPython-only. Tests and `tools/` run on the desktop.

## Verification gate

- `uv run pytest` — always

## Known issue: no shell heredocs

In the nono sandbox, `/tmp` is write-only, and zsh creates heredoc temp files there. A heredoc fails
with `can't create temp file for here document: permission denied`, and `cat > file <<EOF` leaves
an empty file behind. Create and change files with the file writing/editing tools instead. For
multi-line commit messages, repeat `git commit -m`.
