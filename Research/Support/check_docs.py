"""Check local inline links in the TrioAdapt markdown tree without network access."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r"\]\(([^()\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*$")


def lines(source):
    """The research notes use fenced commands and simple inline markdown links."""
    inside = False
    for number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            inside = not inside
        elif not inside:
            yield number, line


def anchors(target):
    result = set()
    for _, line in lines(target):
        match = HEADING.match(line)
        if match:
            name = re.sub(r"[^\w -]", "", match.group(1).lower()).replace(" ", "-")
            suffix = 0
            key = name
            while key in result:
                suffix += 1
                key = f"{name}-{suffix}"
            result.add(key)
    return result


def audit(root, sources):
    root = root.resolve()
    issues = []
    count = 0
    for source in sources:
        for number, line in lines(source):
            for raw in LINK.findall(line):
                link = urlsplit(raw)
                if link.netloc or link.scheme:
                    continue
                count += 1
                target = (source.parent / unquote(link.path)).resolve() if link.path else source
                if not target.is_relative_to(root) or not target.exists():
                    issues.append(f"{source.relative_to(root)}:{number}: missing local target {raw}")
                elif link.fragment and target.is_file() and target.suffix == ".md":
                    if unquote(link.fragment) not in anchors(target):
                        issues.append(f"{source.relative_to(root)}:{number}: missing section {raw}")
    return count, issues


def documents(root):
    # Skip caches and archives, including snapshots of previous research notes.
    paths = [root / "README.md", root / "AGENTS.md", root / "DEVELOPMENT_LOG.md"]
    for folder, dirs, names in (root / "Research").walk():
        dirs[:] = [name for name in dirs if not name.startswith(".") and name != "__pycache__"]
        paths.extend(folder / name for name in names if name.endswith(".md"))
    return sorted(paths)


if __name__ == "__main__":
    files = documents(ROOT)
    count, problems = audit(ROOT, files)
    if problems:
        raise SystemExit("\n".join(problems))
    print(f"Checked {count} local inline links across {len(files)} markdown files.")
