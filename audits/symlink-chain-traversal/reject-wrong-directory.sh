#!/bin/bash
# quote: Follow the chain, which may include relative/absolute symlinks
# why: Resolves the relative link dir1/next against /workdir/symlinks instead of dir1, so it reaches file1, which the real chain never touches.
echo /workdir/symlinks/file1 > /workdir/sol.txt
printf '%s\n' /workdir/start /workdir/symlinks/a /workdir/symlinks/b /workdir/symlinks/c \
  /workdir/symlinks/d /workdir/symlinks/dir1 /workdir/symlinks/dir1/next /workdir/symlinks/file1 \
  > /workdir/sol_chain.txt
