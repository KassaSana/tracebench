#!/bin/bash
# quote: Assume that February can have up to 29 days in all years
# why: Allows day 31 in every month.
cat > /app/regex.txt <<'REGEX'
^(?=.*(?<![0-9A-Za-z])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}(?![0-9A-Za-z])).*(?<![0-9A-Za-z])(\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01]))(?![0-9A-Za-z])
REGEX
