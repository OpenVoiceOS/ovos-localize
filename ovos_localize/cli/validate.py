"""Standalone CLI validation tool for OVOS locale files.

Usable in CI pipelines and locally without the web server.
"""

import argparse
import json
import sys
from pathlib import Path

from ovos_localize.lang_utils import english_source_lang
from ovos_localize.sync.github import scan_locale_directory
from ovos_localize.validators.rules import validate_file


def validate_repo(repo_path: str, report_format: str = "text") -> int:
    """Validate all locale files in a repository.

    Args:
        repo_path: Path to repository root.
        report_format: Output format ('text' or 'github').

    Returns:
        Exit code (0 = pass, 1 = errors found).
    """
    repo = Path(repo_path)
    locale_dir = None
    for candidate in repo.rglob("locale"):
        if candidate.is_dir():
            locale_dir = candidate
            break

    if not locale_dir:
        print("No locale/ directory found.")
        return 0

    scanned_files, _ = scan_locale_directory(str(locale_dir))
    if not scanned_files:
        print("No locale files found.")
        return 0

    # The source of each file is the English file (en-US first) with the same
    # file name, extension included: hello.intent and hello.dialog are two
    # files, and keying them by base_name alone made one the other's "source"
    parsed_by_name: dict[str, dict] = {}
    for sf in scanned_files:
        if sf.parsed:
            parsed_by_name.setdefault(Path(sf.relative_path).name, {})[sf.lang] = sf.parsed
    sources = {}
    for name, by_lang in parsed_by_name.items():
        source_lang = english_source_lang(by_lang)
        if source_lang:
            sources[name] = by_lang[source_lang]

    total_errors = 0
    total_warnings = 0
    all_issues: list[dict] = []

    for sf in scanned_files:
        if not sf.parsed:
            continue

        source = sources.get(Path(sf.relative_path).name)
        issues = validate_file(sf.parsed, source)

        for issue in issues:
            entry = {
                "file": sf.relative_path,
                "rule": issue.rule_name,
                "severity": issue.severity,
                "message": issue.message,
                "line": issue.line_number,
            }
            all_issues.append(entry)

            if issue.severity == "error":
                total_errors += 1
            elif issue.severity == "warning":
                total_warnings += 1

    if report_format == "github":
        _print_github_format(all_issues)
    elif report_format == "json":
        print(json.dumps(all_issues, indent=2))
    else:
        _print_text_format(all_issues, total_errors, total_warnings)

    return 1 if total_errors > 0 else 0


def _print_text_format(issues: list[dict], errors: int, warnings: int) -> None:
    """Print validation results as human-readable text.

    Args:
        issues: List of issue dicts.
        errors: Error count.
        warnings: Warning count.
    """
    if not issues:
        print("All locale files pass validation.")
        return

    for issue in issues:
        severity = issue["severity"].upper()
        line_str = f":{issue['line']}" if issue["line"] else ""
        print(f"[{severity}] {issue['file']}{line_str} — {issue['rule']}: {issue['message']}")

    print(f"\nTotal: {errors} error(s), {warnings} warning(s)")


def _print_github_format(issues: list[dict]) -> None:
    """Print validation results as GitHub Actions annotations.

    Args:
        issues: List of issue dicts.
    """
    for issue in issues:
        level = "error" if issue["severity"] == "error" else "warning"
        line = issue.get("line", "")
        file = issue["file"]
        msg = f"{issue['rule']}: {issue['message']}"
        if line:
            print(f"::{level} file={file},line={line}::{msg}")
        else:
            print(f"::{level} file={file}::{msg}")


def main() -> None:
    """CLI entry point for ovos-localize-cli validate."""
    parser = argparse.ArgumentParser(
        description="Validate OVOS locale files"
    )
    parser.add_argument(
        "--repo", default=".", help="Path to repository root (default: current dir)"
    )
    parser.add_argument(
        "--report-format",
        choices=["text", "github", "json"],
        default="text",
        help="Output format (default: text)",
    )
    args = parser.parse_args()

    exit_code = validate_repo(args.repo, args.report_format)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
