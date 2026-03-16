import yaml

from ..vault import Vault


def list_notes(vault: Vault, folder: str = "") -> list[str]:
    base = vault.resolve(folder) if folder else vault.root
    if not base.exists():
        return []
    return sorted(str(p.relative_to(vault.root)) for p in base.rglob("*.md"))


def search_notes(vault: Vault, query: str, max_results: int = 20) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    query_lower = query.lower()
    for note_path in vault.root.rglob("*.md"):
        try:
            content = note_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        idx = content.lower().find(query_lower)
        if idx == -1:
            continue
        start = max(0, idx - 80)
        end = min(len(content), idx + len(query) + 80)
        snippet = content[start:end].replace("\n", " ").strip()
        results.append({
            "path": str(note_path.relative_to(vault.root)),
            "snippet": f"...{snippet}...",
        })
        if len(results) >= max_results:
            break
    return results


def search_by_tag(vault: Vault, tag: str) -> list[str]:
    results: list[str] = []
    for note_path in vault.root.rglob("*.md"):
        try:
            content = note_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not content.startswith("---"):
            continue
        end = content.find("---", 3)
        if end == -1:
            continue
        try:
            fm = yaml.safe_load(content[3:end].strip())
        except yaml.YAMLError:
            continue
        if not isinstance(fm, dict):
            continue
        tags = fm.get("tags", [])
        if isinstance(tags, str):
            tags = [tags]
        if isinstance(tags, list) and tag in tags:
            results.append(str(note_path.relative_to(vault.root)))
    return results
