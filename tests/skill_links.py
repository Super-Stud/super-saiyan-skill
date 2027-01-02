"""Check Markdown file destinations from a standalone Skill folder."""

from pathlib import PureWindowsPath
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt


def markdown_links(document):
    parser = MarkdownIt("commonmark").enable("table")
    # Retain file URLs for validation; the AST is inspected, never rendered.
    parser.validateLink = lambda _: True

    def destinations(tokens):
        for token in tokens:
            if token.type == "link_open":
                yield token.attrGet("href")
            elif token.type == "image":
                yield token.attrGet("src")
            elif token.children:
                yield from destinations(token.children)

    return destinations(parser.parse(document))


def broken_links(folder):
    root = folder.resolve()
    findings = []
    for document in sorted(folder.rglob("*.md")):
        for destination in markdown_links(document.read_text(encoding="utf-8")):
            reason = link_problem(root, document, destination)
            if reason:
                findings.append({"file": document.relative_to(folder).as_posix(), "target": destination, "reason": reason})
    return findings


def link_problem(root, document, destination):
    try:
        url = urlsplit(destination)
        path = unquote(url.path)
        if url.scheme == "file" or PureWindowsPath(unquote(destination)).drive:
            return "outside_skill"
        if url.scheme or url.netloc or not path:
            return None
        if path.startswith("/"):
            return "outside_skill"
        resolved = (document.parent / path).resolve()
        if not resolved.is_relative_to(root):
            return "outside_skill"
        return None if resolved.exists() else "missing"
    except (OSError, ValueError, RuntimeError):
        return "invalid_destination"
