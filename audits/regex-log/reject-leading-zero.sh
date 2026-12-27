#!/bin/bash
# quote: IPv4 addresses use normal decimal notation without leading zeros in each octet.
# why: Accepts an address such as 10.0.0.05.
cat > /app/regex.txt <<'REGEX'
^(?=.*(?<![0-9A-Za-z])(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}(?![0-9A-Za-z])).*(?<![0-9A-Za-z])(\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\d|30)|02-(?:0[1-9]|[12]\d)))(?![0-9A-Za-z])
REGEX
