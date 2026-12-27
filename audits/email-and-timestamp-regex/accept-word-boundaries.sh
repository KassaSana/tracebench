#!/bin/bash
# quote: Use word boundaries to prevent matching within larger numbers
# why: Same as the reference, but the timestamp uses \b word boundaries as the instruction says, instead of digit lookarounds.
cat > /app/regex.txt <<'REGEX'
(?P<email>[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)*@(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+[a-zA-Z][a-zA-Z0-9]*)|(?P<timestamp>\b(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]\b)
REGEX
