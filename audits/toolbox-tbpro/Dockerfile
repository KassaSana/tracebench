# Preloads what Terminal-Bench Pro graders download (uv 0.7.13, pytest 8.4.1
# and common scientific packages), so that repeats can run with --network none.
# The graders themselves are not changed: their own install steps fail offline,
# and `uv add` then resolves from this cache.
FROM python:3.13-slim-bookworm
RUN pip install --no-cache-dir uv==0.7.13 \
 && mkdir -p /root/.local/bin \
 && cp "$(command -v uv)" "$(command -v uvx)" /root/.local/bin/ \
 && printf 'export PATH="$HOME/.local/bin:$PATH"\nexport UV_OFFLINE=1\n' > /root/.local/bin/env
RUN mkdir /tmp/warm && cd /tmp/warm \
 && /root/.local/bin/uv init -q \
 && /root/.local/bin/uv add -q pytest==8.4.1 \
 && /root/.local/bin/uv add -q numpy pandas scipy \
 && cd / && rm -rf /tmp/warm
