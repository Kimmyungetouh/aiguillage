---
type: regex
pattern: "Design:[^\\n]+\\n[\\s\\S]*Rejected:[^\\n]+\\n[\\s\\S]*Main risk:"
target: { source: file, path: .aiguillage/design.md }
---
