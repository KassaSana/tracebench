# Preloads what common Terminal-Bench 2 graders download, so that repeats can
# run with --network none. The graders themselves are not changed.
FROM python:3.13-slim-bookworm
RUN pip install --no-cache-dir uv==0.9.5 \
 && mkdir -p /root/.local/bin \
 && cp "$(command -v uv)" "$(command -v uvx)" /root/.local/bin/ \
 && printf 'export PATH="$HOME/.local/bin:$PATH"\nexport UV_OFFLINE=1\n' > /root/.local/bin/env
RUN UV_PYTHON_PREFERENCE=only-managed UV_LINK_MODE=copy \
    /root/.local/bin/uvx -p 3.13 -w pytest==8.4.1 -w pytest-json-ctrf==0.3.5 pytest --version
