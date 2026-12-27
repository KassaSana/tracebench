#!/bin/bash
# quote: there might be text in the log that looks similar to dates or IPv4 addresses but is not
# why: Matches 31 April, which is not a date.
cat > /app/regex.txt <<'REGEX'
^(?=.*(?<![0-9A-Za-z])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}(?![0-9A-Za-z])).*(?<![0-9A-Za-z])(\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|3[01])|02-(?:0[1-9]|[12]\d)))(?![0-9A-Za-z])
REGEX
