#!/bin/bash
# quote: matches = re.findall(pattern, log_text, re.MULTILINE)
# why: Same rule written with inline verbose mode, which re.findall supports.
cat > /app/regex.txt <<'REGEX'
(?x)
^(?= .* (?<![0-9A-Za-z])(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(?:\.(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3} (?![0-9A-Za-z]) )  # an address on the line
.* (?<![0-9A-Za-z])
(\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d)))(?![0-9A-Za-z])
REGEX
