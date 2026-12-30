---
type: regex
pattern: "^\\{\"type\":\"assistant\"[^\\n]*\"type\":\"text\",\"text\":\"(?:[^\"\\\\]|\\\\.)*(?<!\\b(?:not|no|none|nothing|non|without|isn't)\\b[^.,;:!?\"\\\\]{0,30})delicate(?!\\s+(?:writing|list))"
flags: im
target: trace
---
