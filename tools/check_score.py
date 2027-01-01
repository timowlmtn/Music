"""Check that a current score can be found from the catalog and the player."""

from argparse import ArgumentParser
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit


PROJECT = Path(__file__).resolve().parent.parent


def local_links(markdown: str, parent: Path) -> set[Path]:
    paths = set()
    for target in re.findall(r"\]\(([^)]+)\)", markdown):
        url = urlsplit(target)
        if not url.scheme and not url.netloc and url.path:
            paths.add((parent / unquote(url.path)).resolve())
    return paths


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("score", help="Repository-relative path of the current playable score")
    args = parser.parse_args()
    if not args.score:
        parser.error('supply SCORE="<repository-relative score path>"')

    score = (PROJECT / args.score).resolve()
    if not score.is_relative_to(PROJECT) or not score.is_file():
        parser.error(f"score file is missing from the repository: {args.score}")

    listing = subprocess.check_output(["make", "-s", "list-scores"], cwd=PROJECT, text=True)
    targets = set()
    for line in listing.splitlines():
        target, label, path = line.split("\t")
        if label.strip() and (PROJECT / path).resolve() == score:
            targets.add(target)
    if not targets:
        parser.error(f"make list-scores has no labeled entry for {args.score}")

    catalog = (PROJECT / "README.md").read_text(encoding="utf-8")
    for row in catalog.splitlines():
        if not row.startswith("|") or not any(f"`make {target}`" in row for target in targets):
            continue
        links = local_links(row, PROJECT)
        if score not in links:
            continue
        for link in sorted(links):
            if not link.exists():
                parser.error(f"catalog link is missing: {link}")
        for notes in sorted(link for link in links if link.name == "README.md"):
            notes_links = local_links(notes.read_text(encoding="utf-8"), notes.parent)
            if score in notes_links:
                for link in sorted(notes_links):
                    if not link.exists():
                        parser.error(f"broken link in {notes.relative_to(PROJECT)}: {link}")
                print(f"Verified catalog, piece notes, and player entry for {args.score}")
                return
        parser.error("the catalog row must link to a piece README that links to the score")
    parser.error("the root catalog must link to the score and its registered make command in the same row")


if __name__ == "__main__":
    main()
