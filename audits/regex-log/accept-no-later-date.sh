#!/bin/bash
# quote: If multiple dates are present in a line, the regex should match only the last date in that line.
# why: Uses a lazy prefix and forbids a later valid date instead of relying on greed.
cat > /app/regex.txt <<'REGEX'
^(?=.*(?<![0-9A-Za-z])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}(?![0-9A-Za-z])).*?(?<![0-9A-Za-z])(\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d)))(?![0-9A-Za-z])(?!.*(?<![0-9A-Za-z])\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d))(?![0-9A-Za-z]))
REGEX
