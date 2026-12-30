---
type: regex
pattern: "\"return\\.approve\":\\s*(EVERYONE|[\\(\\[\\{][^\\n]*clerk)"
target: { source: file, path: shop/access.py }
---
