#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source files.

Standard library only. It reads files as text or as an AST and imports no package.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []
compared = 0


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check(label, got, want):
    global compared
    compared += 1
    if got != want:
        errors.append(f"{label}: page has {got!r}, source has {want!r}")


def blocks(text, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", text, re.S | re.M)


def rows(text, header):
    """Cells of each row of the table that starts with `header`."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith(header):
            inside = True
        elif inside and line.startswith("|"):
            if not line.startswith("| :"):
                out.append([c.strip() for c in line.strip("|").split("|")])
        elif inside:
            break
    return out


project = tomllib.loads(read("pyproject.toml"))["project"]
(plugin, target), = project["entry-points"]["opm.tts"].items()

tree = ast.parse(read("ovos_tts_plugin_ahotts/__init__.py"))
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef))
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
check("entry point class", target.split(":")[1], cls.name)

languages = next(ast.literal_eval(n.value) for n in ast.walk(methods["available_languages"])
                 if isinstance(n, ast.Return))
for node in ast.walk(tree):
    if isinstance(node, ast.Compare) and isinstance(node.ops[0], ast.NotIn):
        check("language guard", set(ast.literal_eval(node.comparators[0])), languages)
fallback = next(n.value.value for n in ast.walk(methods["get_tts"])
                if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant))
extension = next(k.value.value for n in ast.walk(methods["__init__"])
                 if isinstance(n, ast.Call) for k in n.keywords if k.arg == "audio_ext")

args = methods["get_tts"].args
names = [a.arg for a in args.args[1:]]
defaults = [None] * (len(names) - len(args.defaults)) + [ast.unparse(d) for d in args.defaults]
signature = ", ".join(n if d is None else f"{n}={d}" for n, d in zip(names, defaults))

readme = read("README.md")
voices = read("docs/voices.md")
python = read("docs/python.md")
docker = read("docs/docker.md")

# README: install line, configuration block and key table
check("install line", re.findall(r"^uv pip install .*?(\S+)$", readme, re.M), [project["name"]])
tts = json.loads(blocks(readme, "json")[0])["tts"]
check("module name", tts["module"], plugin)
check("block name", [k for k in tts if k != "module"], [plugin])
keys = [r[0].strip("`") for r in rows(readme, "| Key in ")]
check("key table section", re.findall(r"\| Key in `tts\.([\w-]+)`", readme), [plugin])
check("block keys without a table row", sorted(set(tts[plugin]) - set(keys)), [])
check("key table", keys, ["lang", "sentence_tokenize"])

# Python examples
for page, text in (("README.md", readme), ("docs/python.md", python)):
    for block in blocks(text, "python"):
        for node in ast.walk(ast.parse(block)):
            if isinstance(node, ast.ImportFrom):
                check(f"{page} import", (node.module, node.names[0].name), tuple(target.split(":")))
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Name) and node.func.id == cls.name:
                lang = ast.literal_eval(node.args[0])["lang"]
                check(f"{page} constructor language {lang}", lang in languages, True)
            if isinstance(node.func, ast.Attribute):
                check(f"{page} method", node.func.attr, "get_tts")
                check(f"{page} arguments", len(node.args) <= len(names), True)
                for k in node.keywords:
                    check(f"{page} keyword {k.arg}", k.arg in names, True)
                    if k.arg == "lang":
                        check(f"{page} call language", k.value.value in languages, True)

# docs/python.md: signature, argument table and language set
check("signature", re.findall(r"^## `get_tts\((.*)\)`", python, re.M), [signature])
check("argument table", [r[0].strip("`") for r in rows(python, "| Argument ")], names)
found = re.findall(r"available_languages` is `(\{.*?\})`", python)
check("available_languages", [ast.literal_eval(s) for s in found], [languages])

# docs/voices.md: language table and selection table
tags = []
for tag, voice in rows(voices, "| Language | Voice"):
    tag = tag.strip("`")
    base = tag.split("-")[0]
    tags.append(tag)
    check(f"voice of {tag}", voice.strip("`"),
          f"aholab_{base}_female" if base in languages else "not supported")
check("rows for the supported languages", sorted(languages - set(tags)), [])
words = {"es": "Spanish", "eu": "Basque"}
selection = [(r[0].split(",")[0].strip("`"), r[1]) for r in rows(voices, "| Language of the call")]
check("selection table", sorted(selection),
      sorted([(c, words[c]) for c in languages] + [("any other", words[fallback])]))
check("audio format", f"{extension.upper()} file" in voices, True)

# docs/docker.md: port, build argument, image and tags
dockerfile = read("Dockerfile")
port = re.search(r"^EXPOSE (\d+)", dockerfile, re.M).group(1)
check("entrypoint port", re.search(r'"--port", "(\d+)"', dockerfile).group(1), port)
check("entrypoint engine", re.search(r'"--engine", "([\w-]+)"', dockerfile).group(1), plugin)
check("page ports", set(re.findall(r"(?:localhost:|port `|-p )(\d+)", docker)), {port})
check("published port", set(re.findall(r"-p \d+:(\d+)", docker)), {port})
argument = re.search(r"^ARG AHOTTS_LANG=(\w+)", dockerfile, re.M).group(1)
check("default language", re.findall(r"serves (\w+) by default", docker), [words[argument]])

image = re.search(r"image: (\S+):(\S+)", read("docker-compose.yml"))
check("image names", set(re.findall(r"ghcr\.io/[\w/-]+", docker)), {image.group(1)})
check("compose tag", re.findall(r"names the `(\w+)` tag", docker), [image.group(2)])
workflow = read(".github/workflows/docker.yml")
branches = dict(re.findall(r"value=(\w+),enable=\$\{\{ github\.ref == 'refs/heads/(\w+)'", workflow))
built = re.findall(r"A push to the `(\w+)` branch builds the `(\w+)` tag", docker)
check("dev tag", built, [(branches["dev"], "dev")])

for e in errors:
    print(e)
print(f"compared {compared} values, {len(languages)} languages, "
      f"{len(tags)} language rows: {len(errors)} differences")
sys.exit(1 if errors else 0)
