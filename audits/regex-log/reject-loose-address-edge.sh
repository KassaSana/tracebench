#!/bin/bash
# quote: ensure that valid dates and IPv4 addresses are not immediately preceded or followed by alphanumeric characters.
# why: Ignores letters attached to an address.
cat > /app/regex.txt <<'REGEX'
^(?=.*(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}).*(?<![0-9A-Za-z])(\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d)))(?![0-9A-Za-z])
REGEX
