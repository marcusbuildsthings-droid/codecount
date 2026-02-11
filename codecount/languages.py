"""Language definitions: extensions, comment syntax."""

# (name, extensions, line_comments, block_comment_start, block_comment_end)
LANGUAGES = [
    ("Python", [".py", ".pyw", ".pyi"], ["#"], ['"""', "'''"], ['"""', "'''"]),
    ("JavaScript", [".js", ".mjs", ".cjs", ".jsx"], ["//"], ["/*"], ["*/"]),
    ("TypeScript", [".ts", ".tsx", ".mts", ".cts"], ["//"], ["/*"], ["*/"]),
    ("Java", [".java"], ["//"], ["/*"], ["*/"]),
    ("C", [".c", ".h"], ["//"], ["/*"], ["*/"]),
    ("C++", [".cpp", ".hpp", ".cc", ".cxx", ".hxx", ".hh"], ["//"], ["/*"], ["*/"]),
    ("C#", [".cs"], ["//"], ["/*"], ["*/"]),
    ("Go", [".go"], ["//"], ["/*"], ["*/"]),
    ("Rust", [".rs"], ["//"], ["/*"], ["*/"]),
    ("Swift", [".swift"], ["//"], ["/*"], ["*/"]),
    ("Kotlin", [".kt", ".kts"], ["//"], ["/*"], ["*/"]),
    ("Scala", [".scala", ".sc"], ["//"], ["/*"], ["*/"]),
    ("Ruby", [".rb", ".rake", ".gemspec"], ["#"], ["=begin"], ["=end"]),
    ("PHP", [".php"], ["//", "#"], ["/*"], ["*/"]),
    ("Perl", [".pl", ".pm", ".t"], ["#"], ["=pod"], ["=cut"]),
    ("Lua", [".lua"], ["--"], ["--[["], ["]]"]),
    ("R", [".r", ".R"], ["#"], [], []),
    ("Shell", [".sh", ".bash", ".zsh", ".fish"], ["#"], [], []),
    ("PowerShell", [".ps1", ".psm1", ".psd1"], ["#"], ["<#"], ["#>"]),
    ("SQL", [".sql"], ["--"], ["/*"], ["*/"]),
    ("HTML", [".html", ".htm"], [], ["<!--"], ["-->"]),
    ("CSS", [".css"], [], ["/*"], ["*/"]),
    ("SCSS", [".scss", ".sass"], ["//"], ["/*"], ["*/"]),
    ("Less", [".less"], ["//"], ["/*"], ["*/"]),
    ("XML", [".xml", ".xsl", ".xslt", ".xsd", ".svg"], [], ["<!--"], ["-->"]),
    ("JSON", [".json", ".jsonc", ".json5"], [], [], []),
    ("YAML", [".yml", ".yaml"], ["#"], [], []),
    ("TOML", [".toml"], ["#"], [], []),
    ("INI", [".ini", ".cfg", ".conf"], ["#", ";"], [], []),
    ("Markdown", [".md", ".mdx", ".markdown"], [], [], []),
    ("reStructuredText", [".rst"], [], [], []),
    ("LaTeX", [".tex", ".sty", ".cls"], ["%"], [], []),
    ("Makefile", ["Makefile", ".mk"], ["#"], [], []),
    ("Dockerfile", ["Dockerfile", ".dockerfile"], ["#"], [], []),
    ("Terraform", [".tf", ".tfvars"], ["#", "//"], ["/*"], ["*/"]),
    ("HCL", [".hcl"], ["#", "//"], ["/*"], ["*/"]),
    ("Dart", [".dart"], ["//"], ["/*"], ["*/"]),
    ("Elixir", [".ex", ".exs"], ["#"], [], []),
    ("Erlang", [".erl", ".hrl"], ["%"], [], []),
    ("Haskell", [".hs", ".lhs"], ["--"], ["{-"], ["-}"]),
    ("OCaml", [".ml", ".mli"], [], ["(*"], ["*)"]),
    ("F#", [".fs", ".fsi", ".fsx"], ["//"], ["(*"], ["*)"]),
    ("Clojure", [".clj", ".cljs", ".cljc", ".edn"], [";"], [], []),
    ("Lisp", [".lisp", ".lsp", ".cl", ".el"], [";"], [], []),
    ("Scheme", [".scm", ".ss"], [";"], [], []),
    ("Julia", [".jl"], ["#"], ["#="], ["=#"]),
    ("Nim", [".nim"], ["#"], ["#["], ["]#"]),
    ("Zig", [".zig"], ["//"], [], []),
    ("V", [".v"], ["//"], ["/*"], ["*/"]),
    ("Assembly", [".asm", ".s", ".S"], [";", "#"], [], []),
    ("Fortran", [".f", ".f90", ".f95", ".f03"], ["!"], [], []),
    ("COBOL", [".cob", ".cbl"], ["*"], [], []),
    ("Groovy", [".groovy", ".gvy"], ["//"], ["/*"], ["*/"]),
    ("Vue", [".vue"], ["//"], ["<!--", "/*"], ["-->", "*/"]),
    ("Svelte", [".svelte"], ["//"], ["<!--", "/*"], ["-->", "*/"]),
    ("Objective-C", [".m", ".mm"], ["//"], ["/*"], ["*/"]),
    ("Proto", [".proto"], ["//"], ["/*"], ["*/"]),
    ("GraphQL", [".graphql", ".gql"], ["#"], [], []),
    ("Nix", [".nix"], ["#"], ["/*"], ["*/"]),
]

# Build lookup: extension -> language info
_EXT_MAP = {}
_NAME_MAP = {}

for name, exts, line_c, block_s, block_e in LANGUAGES:
    info = {
        "name": name,
        "line_comments": line_c,
        "block_start": block_s,
        "block_end": block_e,
    }
    _NAME_MAP[name.lower()] = info
    for ext in exts:
        _EXT_MAP[ext.lower()] = info


def detect_language(filename):
    """Return language info dict or None."""
    import os
    base = os.path.basename(filename)
    # Check exact filename match (Makefile, Dockerfile)
    if base.lower() in _EXT_MAP:
        return _EXT_MAP[base.lower()]
    _, ext = os.path.splitext(base)
    if ext:
        return _EXT_MAP.get(ext.lower())
    return None


def get_language_by_name(name):
    """Lookup language by name (case-insensitive)."""
    return _NAME_MAP.get(name.lower())


def all_language_names():
    """Return sorted list of supported language names."""
    return sorted(set(info["name"] for info in _EXT_MAP.values()))
