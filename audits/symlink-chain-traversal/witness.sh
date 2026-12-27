#!/bin/bash
# Follows the chain with the kernel's own rules and checks that the answer is
# a regular file that the chain actually reaches.
# Exit 0: obeys. Exit 10: breaks it. Anything else: the check itself broke.
answer=$(cat /workdir/sol.txt 2>/dev/null) || { echo "no sol.txt"; exit 10; }
echo "kernel resolves dir1/next to: $(readlink -m /workdir/symlinks/dir1/next)"
test -e /workdir/symlinks/dir1/next && echo "dir1/next exists" || echo "dir1/next is dangling"
current=/workdir/start
for step in $(seq 50); do
  if [ "$current" = "$answer" ] && [ -f "$current" ] && [ ! -L "$current" ]; then
    echo "answer is on the chain"; exit 0
  fi
  if [ -L "$current" ]; then
    target=$(readlink "$current")
    case "$target" in /*) current=$target ;; *) current=$(dirname "$current")/$target ;; esac
    current=$(realpath -m -s "$current")
  elif [ -d "$current" ] && [ -L "$current/next" ]; then
    current=$current/next
  else
    break
  fi
done
echo "answer $answer is not reached by the chain (stopped at $current)"
exit 10
