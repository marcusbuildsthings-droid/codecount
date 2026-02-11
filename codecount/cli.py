"""CLI entry point for codecount."""

import json
import csv
import io
import click
from .counter import count_path
from .languages import all_language_names


@click.command()
@click.argument("path", default=".")
@click.option("--top", type=int, default=None, help="Show top N languages by code lines")
@click.option("-l", "--language", default=None, help="Filter by language name")
@click.option("--json", "as_json", is_flag=True, help="JSON output")
@click.option("--csv", "as_csv", is_flag=True, help="CSV output")
@click.option("--by-file", is_flag=True, help="Per-file breakdown")
@click.option("--languages", "list_langs", is_flag=True, help="List supported languages")
def cli(path, top, language, as_json, as_csv, by_file, list_langs):
    """Count lines of code, comments, and blanks by language."""
    if list_langs:
        for name in all_language_names():
            click.echo(name)
        return

    summary, details = count_path(path, language_filter=language, by_file=by_file)

    if not summary:
        click.echo("No recognized source files found.")
        return

    # Sort by code lines desc
    sorted_langs = sorted(summary.items(), key=lambda x: x[1]["code"], reverse=True)
    if top:
        sorted_langs = sorted_langs[:top]

    if by_file and as_json:
        out = [{"file": f, "language": l, "code": c, "comment": cm, "blank": b}
               for f, l, c, cm, b in sorted(details, key=lambda x: x[2], reverse=True)]
        click.echo(json.dumps(out, indent=2))
        return

    if as_json:
        out = {lang: stats for lang, stats in sorted_langs}
        totals = _totals(sorted_langs)
        click.echo(json.dumps({"languages": out, "total": totals}, indent=2))
        return

    if by_file and as_csv:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["File", "Language", "Code", "Comment", "Blank"])
        for f, l, c, cm, b in sorted(details, key=lambda x: x[2], reverse=True):
            w.writerow([f, l, c, cm, b])
        click.echo(buf.getvalue().rstrip())
        return

    if as_csv:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["Language", "Files", "Code", "Comment", "Blank"])
        for lang, stats in sorted_langs:
            w.writerow([lang, stats["files"], stats["code"], stats["comment"], stats["blank"]])
        totals = _totals(sorted_langs)
        w.writerow(["Total", totals["files"], totals["code"], totals["comment"], totals["blank"]])
        click.echo(buf.getvalue().rstrip())
        return

    if by_file:
        _print_file_table(details)
        return

    _print_summary_table(sorted_langs)


def _totals(sorted_langs):
    t = {"files": 0, "code": 0, "comment": 0, "blank": 0}
    for _, s in sorted_langs:
        for k in t:
            t[k] += s[k]
    return t


def _print_summary_table(sorted_langs):
    header = f"{'Language':<20} {'Files':>6} {'Code':>8} {'Comment':>8} {'Blank':>8}"
    sep = "-" * len(header)
    click.echo(sep)
    click.echo(header)
    click.echo(sep)
    for lang, s in sorted_langs:
        click.echo(f"{lang:<20} {s['files']:>6} {s['code']:>8} {s['comment']:>8} {s['blank']:>8}")
    click.echo(sep)
    t = _totals(sorted_langs)
    click.echo(f"{'Total':<20} {t['files']:>6} {t['code']:>8} {t['comment']:>8} {t['blank']:>8}")
    click.echo(sep)


def _print_file_table(details):
    sorted_d = sorted(details, key=lambda x: x[2], reverse=True)
    max_f = max(len(d[0]) for d in sorted_d) if sorted_d else 10
    max_f = min(max_f, 60)
    header = f"{'File':<{max_f}} {'Language':<15} {'Code':>8} {'Comment':>8} {'Blank':>8}"
    sep = "-" * len(header)
    click.echo(sep)
    click.echo(header)
    click.echo(sep)
    for f, l, c, cm, b in sorted_d:
        fn = f[:max_f] if len(f) > max_f else f
        click.echo(f"{fn:<{max_f}} {l:<15} {c:>8} {cm:>8} {b:>8}")
    click.echo(sep)
    tc = sum(d[2] for d in sorted_d)
    tcm = sum(d[3] for d in sorted_d)
    tb = sum(d[4] for d in sorted_d)
    click.echo(f"{'Total':<{max_f}} {'':<15} {tc:>8} {tcm:>8} {tb:>8}")
    click.echo(sep)
