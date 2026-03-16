import yaml

from ..errors import ErrorCode, ObsidianError
from ..vault import Vault


def _split_frontmatter(content: str, path: str = "") -> tuple[dict, str]:
    """Return (frontmatter_dict, body). Raises YAML_ERROR on malformed YAML."""
    if content.startswith("---"):
        end = content.find("---", 3)
        if end != -1:
            fm_text = content[3:end].strip()
            body = content[end + 3:].lstrip("\n")
            try:
                fm = yaml.safe_load(fm_text) or {}
            except yaml.YAMLError as e:
                raise ObsidianError(
                    ErrorCode.YAML_ERROR, f"Invalid frontmatter YAML in: {path}"
                ) from e
            return fm if isinstance(fm, dict) else {}, body
    return {}, content


def _join_frontmatter(fm: dict, body: str) -> str:
    if fm:
        return f"---\n{yaml.dump(fm, default_flow_style=False, allow_unicode=True)}---\n{body}"
    return body


def get_frontmatter(vault: Vault, path: str) -> dict:
    content = vault.read(path)
    fm, _ = _split_frontmatter(content, path)
    return fm


def update_frontmatter(vault: Vault, path: str, updates: dict) -> str:
    content = vault.read(path)
    fm, body = _split_frontmatter(content, path)
    fm.update(updates)
    vault.write(path, _join_frontmatter(fm, body))
    return f"Frontmatter updated: {path}"
