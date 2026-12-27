#!/bin/bash
# quote: Domain: alphanumeric and hyphens, with at least one dot separator
# why: Same as the reference, but the last domain label may be any alphanumeric label, as the instruction allows. The instruction never asks for a letter in the top-level domain.
cat > /app/regex.txt <<'REGEX'
(?P<email>[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*@(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?)|(?P<timestamp>(?<![0-9])(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?![0-9]))
REGEX
