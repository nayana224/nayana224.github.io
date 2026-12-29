#!/usr/bin/env python3
"""Validate Jekyll _research_feed/ and _notes/ Markdown posts before committing."""

import argparse
import re
import subprocess
import sys
from pathlib import Path

CURRENCY_RE = re.compile(r"^\d[\d,.]*(?:\s*[/–\-~]\s*|\s*[kKmMbBtT%]+|\s+(?:million|billion|thousand|달러|원|만|억|USD|KRW))$", re.I)
MATH_TOKEN_RE = re.compile(r"[\\_^=<>+×→|{}()]")
SIMPLE_VAR_RE = re.compile(r"^(?:-?\d+(?:\.\d+)?|[a-zA-Z]{1,3}(?:['*]|(?:\s*,\s*[a-zA-Z]{1,3})+)?)$")


def is_single_dollar_math(inner: str) -> bool:
    stripped = inner.strip()
    if not stripped or CURRENCY_RE.match(stripped) or stripped.endswith(("/", "–", "-", "~")):
        return False
    if re.match(r"^\d[\d,.]*\s*/[a-zA-Z]+$", stripped):
        return False
    return bool(MATH_TOKEN_RE.search(stripped) or SIMPLE_VAR_RE.match(stripped))


def validate_post(path: Path, repo_root: Path, is_feed: bool = True) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")

    # 1. YAML frontmatter presence & required keys
    if not text.startswith("---\n"):
        errors.append("Missing opening YAML frontmatter '---'")
        return errors
    parts = text.split("---", 2)
    if len(parts) < 3:
        errors.append("Unclosed YAML frontmatter")
        return errors
    fm, body = parts[1], parts[2]

    required_keys = ["layout:", "title:", "date:"]
    if is_feed:
        required_keys.extend(["channel:", "summary:"])
    for key in required_keys:
        if not re.search(rf"^{re.escape(key)}", fm, flags=re.MULTILINE):
            errors.append(f"Frontmatter missing required key '{key.rstrip(':')}'")

    # Check unescaped interior double quotes in quoted YAML scalar lines
    for line in fm.splitlines():
        m = re.match(r'^(title|summary):\s*"(.*)"\s*$', line)
        if m:
            val = m.group(2)
            # An unescaped " inside "..." breaks Jekyll YAML parsing
            if re.search(r'(?<!\\)"', val):
                errors.append(f"Unescaped double quote inside YAML {m.group(1)}")

    # Check frontmatter image exists if declared
    m_fm_img = re.search(r'^image:\s*"?([^"\n]+)"?\s*$', fm, flags=re.MULTILINE)
    if m_fm_img:
        img_ref = m_fm_img.group(1).strip()
        if not img_ref.startswith(("http://", "https://")):
            img_path = repo_root / img_ref.lstrip("/")
            if not img_path.exists() or img_path.stat().st_size == 0:
                errors.append(f"Frontmatter image does not exist: {img_ref}")

    # Check card deck exists if declared (a missing include breaks the whole Jekyll build)
    m_deck = re.search(r'^deck:\s*"?([^"\n]+)"?\s*$', fm, flags=re.MULTILINE)
    if m_deck and not (repo_root / "_includes" / "decks" / f"{m_deck.group(1).strip()}.html").exists():
        errors.append(f"Card deck does not exist: _includes/decks/{m_deck.group(1).strip()}.html")

    # 2. Balanced code fences & no mid-line opening code fences
    lines = body.splitlines()
    fence_count = 0
    in_fence = False
    for lineno, line in enumerate(lines, start=1):
        if re.match(r"^\s*```", line):
            fence_count += 1
            in_fence = not in_fence
            continue
        if not in_fence:
            if re.search(r"[^\s`].*```", line):
                errors.append(f"Mid-line triple backticks on body line {lineno}")
            # 3. Raw single-dollar math outside inline code
            pieces = re.split(r"(`[^`\n]+`)", line)
            for i in range(0, len(pieces), 2):
                for m in re.finditer(
                    r"(?<!\\)(?<!\$)\$(?!\$)(?!\s)([^$\n]+?)(?<!\s)(?<!\\)\$(?!\$)",
                    pieces[i],
                ):
                    if is_single_dollar_math(m.group(1)):
                        errors.append(
                            f"Single-dollar math '${m.group(1)}$' on body line {lineno} (use $$...$$ for Kramdown)"
                        )
            # 4. Raw HTML table closing tag leaked outside HTML table
            if "</table>" in line and "<table" not in body:
                errors.append(f"Orphan </table> tag on body line {lineno}")

    if fence_count % 2 != 0:
        errors.append(f"Unclosed fenced code block (count={fence_count})")

    # 5. Local markdown images exist & are non-empty
    for alt, img_ref in re.findall(r"!\[([^\]]*)\]\(([^)]+)\)", body):
        img_ref = img_ref.strip()
        if img_ref.startswith(("http://", "https://")):
            continue
        img_path = repo_root / img_ref.lstrip("/")
        if not img_path.exists() or img_path.stat().st_size == 0:
            errors.append(f"Broken local image link: ![{alt}]({img_ref})")

    # 6. Minimum body content sanity check
    if len(body.strip()) < 150:
        errors.append(f"Body suspiciously short ({len(body.strip())} chars)")

    return errors


def get_changed_feed_files(repo_root: Path) -> list[Path]:
    res = subprocess.run(
        ["git", "status", "--porcelain", "_research_feed/"],
        cwd=repo_root,
        capture_output=True,
        text=True,
        check=True,
    )
    paths: list[Path] = []
    for line in res.stdout.splitlines():
        if not line.strip():
            continue
        status = line[:2]
        rel = line[3:].strip().strip('"')
        if "D" in status:
            continue
        p = repo_root / rel
        if p.exists() and p.suffix == ".md":
            paths.append(p)
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Jekyll markdown posts.")
    parser.add_argument("--repo-root", default=".", help="Path to repository root")
    parser.add_argument("--feed-only", action="store_true", help="Only validate _research_feed/")
    parser.add_argument(
        "--quarantine-changed-feed",
        action="store_true",
        help="Validate newly added/modified _research_feed/*.md files; remove/revert invalid ones instead of committing broken posts.",
    )
    args = parser.parse_args()
    root = Path(args.repo_root).resolve()

    if args.quarantine_changed_feed:
        targets = get_changed_feed_files(root)
        if not targets:
            print("No changed _research_feed/*.md files to validate.")
            return 0
        quarantined = 0
        for p in targets:
            errs = validate_post(p, root, is_feed=True)
            if errs:
                print(f"[QUARANTINE] {p.relative_to(root)} failed validation:")
                for e in errs:
                    print(f"  - {e}")
                # Check if file is tracked in git; restore if tracked, unlink if untracked
                tracked = subprocess.run(
                    ["git", "ls-files", "--error-unmatch", str(p.relative_to(root))],
                    cwd=root,
                    capture_output=True,
                ).returncode == 0
                if tracked:
                    subprocess.run(["git", "checkout", "--", str(p.relative_to(root))], cwd=root, check=True)
                else:
                    p.unlink(missing_ok=True)
                quarantined += 1
            else:
                print(f"[OK] {p.relative_to(root)}")
        if quarantined:
            print(f"Quarantined {quarantined} invalid post(s) so backup cron can retry cleanly.")
        return 0

    all_errors: dict[Path, list[str]] = {}
    feed_dir = root / "_research_feed"
    if feed_dir.exists():
        for p in sorted(feed_dir.glob("*.md")):
            errs = validate_post(p, root, is_feed=True)
            if errs:
                all_errors[p] = errs

    if not args.feed_only:
        notes_dir = root / "_notes"
        if notes_dir.exists():
            for p in sorted(notes_dir.glob("*.md")):
                if p.name == "welcome.md":
                    continue
                errs = validate_post(p, root, is_feed=False)
                if errs:
                    all_errors[p] = errs

    if all_errors:
        total = sum(len(v) for v in all_errors.values())
        print(f"Validation FAILED: {total} error(s) across {len(all_errors)} file(s).")
        for p, errs in all_errors.items():
            print(f"\n{p.relative_to(root)}:")
            for e in errs:
                print(f"  - {e}")
        return 1

    print("Validation PASSED: 0 errors.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
