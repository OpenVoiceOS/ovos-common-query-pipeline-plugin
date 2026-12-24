"""Compare the tables of README.md and docs/ with the source files.

Standard library only. It reads the source as text or AST and never imports
the package. Run it from any folder: python3 docs/check_examples.py
"""
import ast
import json
import re
import sys
import tomllib
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "ovos_commonqa" / "locale"
ERRORS = []


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def check(label, got, want):
    if got != want:
        ERRORS.append(f"{label}: page has {got!r}, source has {want!r}")


def rows(page, first_header):
    """Cells of each body row of the table whose first header is first_header."""
    out, inside = [], False
    for line in read(page).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == first_header:
            inside = True
        elif inside and line.startswith("|"):
            if not set(cells[0]) <= set("-: "):
                out.append(cells)
        else:
            inside = False
    if not out:
        ERRORS.append(f"{page}: no table with header {first_header!r}")
    return out


def code(cell):
    return re.findall(r"`([^`]*)`", cell)


TREE = ast.parse(read("ovos_commonqa/opm.py"))
CALLS = [n for n in ast.walk(TREE) if isinstance(n, ast.Call)]


def config_defaults():
    """Config keys that opm.py reads, with the default of each."""
    found = {}
    ors = {id(n.values[0]): n.values[1] for n in ast.walk(TREE)
           if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or)}
    for call in CALLS:
        if ast.unparse(call.func) not in ("config.get", "self.config.get"):
            continue
        key = call.args[0]
        if not isinstance(key, ast.Constant):
            continue
        default = call.args[1] if len(call.args) > 1 else ors.get(id(call))
        if default is not None:
            found[key.value] = ast.literal_eval(default)
    return found


def check_config():
    defaults = config_defaults()
    table = {code(r[0])[0]: json.loads(code(r[1])[0]) if code(r[1])[0][:1] in "0123456789tfn"
             else code(r[1])[0] for r in rows("README.md", "Key")}
    check("README key table", table, defaults)
    block = json.loads(re.search(r"```json\n(\{.*?)\n```", read("README.md"), re.S)[1])
    section = block["intents"]["ovos-common-query-pipeline-plugin"]
    for key, value in section.items():
        if key == "max_response_wait":  # the value that ovos-config ships
            check("README json keys", key in defaults, True)
        else:
            check(f"README json {key}", value, defaults.get(key))
    print(f"config keys compared: {len(defaults)}")


def check_entry_point():
    project = tomllib.loads(read("pyproject.toml"))["project"]
    (name, target), = project["entry-points"]["opm.pipeline"].items()
    readme = read("README.md")
    check("README entry point ID", f"`{name}`" in readme, True)
    check("README extra", f"{project['name'].replace('_', '-')}[reranker]" in readme, True)
    check("AGENTS entry point", f"`{target}`" in read("AGENTS.md"), True)
    print(f"entry point compared: {name} = {target}")


def check_topics():
    emitted = set()
    for call in CALLS:
        func = ast.unparse(call.func)
        if func in ("Message", "self.add_event", "message.forward", "message.reply") and call.args:
            arg = call.args[0]
            if isinstance(arg, ast.Constant):
                emitted.add(arg.value)
    emitted |= {"question:action", "question:action.<skill_id>"}
    listed = {t for r in rows("docs/bus-messages.md", "Topic") for t in code(r[0])}
    check("bus topic table", listed, emitted)
    print(f"bus topics compared: {len(emitted)}")


def reject_lists():
    """Names of the .voc files that is_question_like rejects, in call order."""
    method = next(n for n in ast.walk(TREE)
                  if isinstance(n, ast.FunctionDef) and n.name == "is_question_like")
    calls = sorted((n for n in ast.walk(method) if isinstance(n, ast.Call)
                    and ast.unparse(n.func) == "voc_match"), key=lambda n: n.lineno)
    names = [c.args[1].value for c in calls]
    return names[:-1], names[-1]


def norm(text):
    """The fold of ovos-spec-tools: marks inside a word go, other marks separate."""
    text = unicodedata.normalize("NFD", text.strip().lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = "".join(c for c in text if c not in "'’ʼ·‧՚׳״"
                   and unicodedata.category(c) not in ("Pc", "Pd"))
    return " ".join(re.sub(r"[^\w\s]", " ", text).split())


def samples(folder, name):
    path = LOCALE / folder / f"{name}.voc"
    if not path.is_file():
        return []
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def dead_words(folder):
    rejects, question = reject_lists()
    blockers = [norm(s) for name in rejects for s in samples(folder, name)]
    return {word for word in samples(folder, question)
            if any(re.search(rf"(?<!\w){re.escape(b)}(?!\w)", norm(word)) for b in blockers)}


def check_matching():
    rejects, question = reject_lists()
    listed = [code(r[1])[0] for r in rows("docs/matching.md", "Order")]
    check("rule order", listed, [f"{n}.voc" for n in rejects + [question]])

    folders = sorted(p.name for p in LOCALE.iterdir() if p.is_dir())
    seen = set()
    for row in rows("docs/matching.md", "Language"):
        tag = row[0]
        if not code(row[1]):
            check(f"{tag} has no folder", tag.lower() in folders, False)
            continue
        folder = code(row[1])[0]
        seen.add(folder)
        if not samples(folder, question):
            check(f"{tag} questions", row[2], "no")
        else:
            check(f"{tag} questions", row[2], "yes")
        missing = [f"{n}.voc" for n in rejects if not samples(folder, n)]
        check(f"{tag} missing reject lists", code(row[3]), missing)
    check("language table folders", sorted(seen), folders)

    dead = {r[0]: set(code(r[1])) for r in rows("docs/matching.md", "Tag")}
    want = {}
    for folder in folders:
        if dead_words(folder):
            want[folder] = dead_words(folder)
    check("dead question words", {tag.lower(): v for tag, v in dead.items()}, want)

    test = read("tests/test_common_query.py")
    asserted = {m[2]: m[1] == "True" for m in re.finditer(
        r'self\.assert(True|False)\(self\.cc\.is_question_like\("([^"]+)"', test)}
    table = {code(r[0])[0]: r[1] == "yes" for r in rows("docs/matching.md", "Utterance")}
    check("example utterances", table, asserted)
    print(f"locale folders compared: {len(folders)}, example utterances: {len(asserted)}")


def check_prose():
    """Config keys and test values that the pages state outside a table."""
    defaults = config_defaults()
    answers = read("docs/answers.md").split("-->", 1)[1]
    named = set(re.findall(r"`((?:min|max|ignore|extension)_\w+|reranker)(?=[` ])", answers))
    check("answers.md config keys", named - set(defaults), set())
    stated = re.search(r"The default is (\d+) seconds", answers)
    check("answers.md default wait", stated and int(stated[1]), defaults["max_response_wait"])
    test = read("tests/test_question_action_event_path.py")
    values = re.findall(r'^match\.[\w\["\]]+\s+# ("[^"]*")$', read("docs/matching.md"), re.M)
    check("matching.md example values", len(values), 3)
    for value in values:
        check(f"matching.md example {value}", value in test, True)
    print(f"keys in answers.md compared: {len(named)}, example values: {len(values)}")


if __name__ == "__main__":
    check_prose()
    check_entry_point()
    check_config()
    check_topics()
    check_matching()
    for error in ERRORS:
        print("DIFF", error)
    print(f"differences: {len(ERRORS)}")
    sys.exit(1 if ERRORS else 0)
