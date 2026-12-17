from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
errors = []
private = re.compile(
    r"(?i)(?:[a-z]:[\\/]|/(?:home|users)/|192\.168\.|10\.\d+\.|"
    r"172\.(?:1[6-9]|2\d|3[01])\.|[\w.+-]+@[\w.-]+\.\w+|"
    r"-----BEGIN [A-Z ]*PRIVATE KEY|(?:ghp_|sk-)[a-z0-9_-]{20,})"
)
for path in root.rglob("*"):
    rel = path.relative_to(root)
    if ".git" in rel.parts or "__pycache__" in rel.parts:
        continue
    if path.is_symlink() or path.resolve() != path.absolute():
        errors.append(f"{rel} 含有外部連結或路徑轉向")
        continue
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    if private.search(text):
        errors.append(f"{rel} 可能含私人資訊")
    if path.suffix == ".md":
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if "://" not in link and not (path.parent / link).is_file():
                errors.append(f"{rel} 有失效連結")

for name in ("session-handoff", "windows-toolchain-pitfalls"):
    folder = root / "skills" / name
    lines = (folder / "SKILL.md").read_text(encoding="utf-8").splitlines()
    if not (5 <= len(lines) <= 70 and lines[0] == lines[3] == "---"
            and lines[1] == f"name: {name}"
            and re.fullmatch(r'description: "[^"]+"', lines[2])):
        errors.append(f"{name} 標頭或行數不符")
    if not (folder / "agents" / "openai.yaml").is_file():
        errors.append(f"{name} 缺少介面資料")

if errors:
    raise SystemExit("\n".join(errors))
print("兩個技能的結構、文件連結與基本隱私檢查通過")
