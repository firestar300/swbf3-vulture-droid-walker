"""Print the CHANGELOG.md section of one version (used by the release workflow)."""
import sys

version = sys.argv[1]
lines, keep = [], False
for line in open("CHANGELOG.md", encoding="utf-8"):
    if line.startswith("## "):
        keep = line[3:].strip().startswith(version)
        continue
    if keep:
        lines.append(line.rstrip("\n"))
print("\n".join(lines).strip() or f"Release {version}")
