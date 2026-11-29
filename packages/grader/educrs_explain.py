"""educrs error explainer v2 (docs/05-f3-mvp0.md §4, docs/plans/grader-explainer-v2.md).

Turns a learner's error into a stable CODE + parameters, e.g.
    {"id": "name.case", "params": {"name": "Print", "suggestion": "print"}, "lineno": 1}
The app renders the words through i18n (`explain.<id>`), so wording is translatable and the
rules here can be unit-tested in CPython and Pyodide alike.

Rules look at STRUCTURE — exception type, lineno, the learner's source text, names assigned in
the program, builtins — never at the exception message, whose wording changes between Python
versions (F2 finding: 3.15 rewrote "Did you mean").

When a rule is not sure, it stays silent and the generic rule answers: a wrong explanation is
worse for a beginner than a vague one.
"""
from __future__ import annotations

import ast
import builtins
import keyword
import re

IDS = (
    "syntax.smart-quotes",
    "syntax.unterminated-string",
    "syntax.print-no-parens",
    "syntax.unbalanced-brackets",
    "syntax.assign-to-literal",
    "syntax.keyword-name",
    "syntax.bad-name",
    "syntax.missing-quotes",
    "syntax.missing-comma",
    "syntax.generic",
    "indent.expected",
    "indent.unexpected",
    "name.case",
    "name.before-assign",
    "name.typo",
    "name.missing-quotes",
    "name.undefined",
    "type.shadowed-builtin",
    "type.text-plus-number",
    "value.not-an-int",
    "value.not-a-float",
    "runtime.zero-division",
    "runtime.too-much-output",
    "runtime.generic",
)

SMART_QUOTES = "“”‘’"
BUILTIN_NAMES = frozenset(n for n in dir(builtins) if not n.startswith("_"))
# Typo suggestions come from the learner's own names and from these only: with every builtin as a
# candidate, `print(Mars)` was answered with "Did you mean vars?" and `print(num)` with `sum`.
COMMON_CALLS = frozenset({
    "print", "input", "len", "range", "int", "float", "str", "bool", "list", "dict", "set",
    "tuple", "sum", "min", "max", "abs", "round", "sorted", "type",
})
CONSTANTS = frozenset({"True", "False", "None"})
_ASSIGN = r"\s*=(?!=)"
_PAIRS = {"(": ")", "[": "]", "{": "}"}
_CLOSERS = {v: k for k, v in _PAIRS.items()}


def _out(eid, lineno, **params):
    assert eid in IDS, eid
    return {"id": eid, "params": params, "lineno": lineno}


# ------------------------------------------------------------------ tiny lexer
def _lex(line):
    """Tokens of ONE line: (kind, text) with kind in STRING NAME NUMBER OP.
    Returns (tokens, unterminated_quote_char_or_None). Comments are dropped."""
    tokens, i, n = [], 0, len(line)
    while i < n:
        ch = line[i]
        if ch in " \t\r\n":
            i += 1
        elif ch == "#":
            break
        elif ch in "\"'":
            if line.startswith(ch * 3, i):  # triple quotes may span lines: out of scope for v1
                return tokens, None
            j = i + 1
            while j < n and line[j] != ch:
                j += 2 if line[j] == "\\" else 1
            if j >= n:
                return tokens, ch
            tokens.append(("STRING", line[i : j + 1]))
            i = j + 1
        elif ch.isalpha() or ch == "_":
            j = i
            while j < n and (line[j].isalnum() or line[j] == "_"):
                j += 1
            word = line[i:j]
            if j < n and line[j] in "\"'" and word.lower() in {"f", "r", "b", "rb", "br", "fr", "rf", "u"}:
                i = j  # string prefix: let the quote branch read the string
                continue
            tokens.append(("NAME", word))
            i = j
        elif ch.isdigit():
            j = i
            while j < n and (line[j].isalnum() or line[j] in "._"):
                j += 1
            tokens.append(("NUMBER", line[i:j]))
            i = j
        else:
            tokens.append(("OP", ch))
            i += 1
    return tokens, None


def _bracket_problem(code):
    stack = []
    for lineno, line in enumerate(code.splitlines(), 1):
        tokens, _ = _lex(line)
        for kind, text in tokens:
            if kind != "OP":
                continue
            if text in _PAIRS:
                stack.append((text, lineno))
            elif text in _CLOSERS:
                if not stack or stack[-1][0] != _CLOSERS[text]:
                    return {"char": text, "missing": _CLOSERS[text], "line": lineno}
                stack.pop()
    if stack:
        char, lineno = stack[-1]
        return {"char": char, "missing": _PAIRS[char], "line": lineno}
    return None


# ------------------------------------------------------------------ names in the program
def _assigned_names(code):
    """{name: first line it is bound on}. Empty if the code does not parse."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {}
    found = {}

    def bind(name, node):
        line = getattr(node, "lineno", 0)
        if name not in found or line < found[name]:
            found[name] = line

    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bind(node.id, node)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bind(node.name, node)
        elif isinstance(node, ast.arg):
            bind(node.arg, node)
        elif isinstance(node, ast.alias):
            bind((node.asname or node.name).split(".")[0], node)
    return found


def _used_as_call_argument(code, name):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    return any(
        isinstance(node, ast.Call) and any(isinstance(a, ast.Name) and a.id == name for a in node.args)
        for node in ast.walk(tree)
    )


# ------------------------------------------------------------------ explain
def explain(error, code):
    """`error` is the dict produced by educrs_grader.error_info()."""
    etype = error.get("type")
    lineno = error.get("lineno")
    lines = code.splitlines()
    line = lines[lineno - 1] if isinstance(lineno, int) and 0 < lineno <= len(lines) else (error.get("text") or "")
    if etype in ("SyntaxError", "IndentationError", "TabError"):
        return _syntax(etype, code, line, lineno, error.get("offset"), lines)
    if etype == "NameError":
        return _name(error.get("name"), code, lineno)
    if etype == "OutputLimitExceeded" and isinstance(error.get("limit"), int):
        return _out("runtime.too-much-output", lineno, limit=error["limit"])
    found = None
    if etype == "TypeError":
        found = _shadowed_builtin(code, line, lineno) or _text_plus_number(code, lineno)
    elif etype == "ZeroDivisionError":
        found = _zero_division(code, lineno)
    elif etype == "ValueError":
        found = _not_a_number(code, lineno)
    return found or _out("runtime.generic", lineno, type=etype)


def _syntax(etype, code, line, lineno, offset, lines):
    for ch in SMART_QUOTES:
        if ch in line:
            return _out("syntax.smart-quotes", lineno, char=ch)

    if etype == "IndentationError":
        # Before "unexpected": a line under `if b:  # note` is indented too little, not too much.
        header = _block_header(lines, lineno, offset)
        if header:
            return _out("indent.expected", lineno, line=header)

    if etype == "IndentationError" and line[:1] in (" ", "\t"):
        prev = next((lines[i].rstrip() for i in range(lineno - 2, -1, -1) if lines[i].strip()), "") if lineno else ""
        if not prev.endswith(":"):
            return _out("indent.unexpected", lineno)

    tokens, open_quote = _lex(line)
    if open_quote:
        return _out("syntax.unterminated-string", lineno, quote=open_quote)

    if re.match(r"^\s*print\b(?!\s*[(=.])\s*\S", line):
        return _out("syntax.print-no-parens", lineno)

    brackets = _bracket_problem(code)
    if brackets:
        return _out("syntax.unbalanced-brackets", brackets["line"], char=brackets["char"], missing=brackets["missing"])

    m = re.match(r"^\s*(?P<lit>([\"']).*\2|\d[\d_.]*)" + _ASSIGN + r"\s*(?P<name>[A-Za-z_]\w*)\s*$", line)
    if m:
        return _out("syntax.assign-to-literal", lineno, name=m.group("name"), value=m.group("lit"))

    m = re.match(r"^\s*(?P<name>[A-Za-z_]\w*)" + _ASSIGN, line)
    if m and keyword.iskeyword(m.group("name")):
        return _out("syntax.keyword-name", lineno, name=m.group("name"))

    m = re.match(r"^\s*(?P<lhs>[A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)+)" + _ASSIGN, line)
    if m:
        lhs = " ".join(m.group("lhs").split())
        return _out("syntax.bad-name", lineno, name=lhs, suggestion=lhs.replace(" ", "_"))
    m = re.match(r"^\s*(?P<lhs>\d+[A-Za-z_]\w*)" + _ASSIGN, line)
    if m:
        lhs = m.group("lhs")
        digits = re.match(r"\d+", lhs).group(0)
        return _out("syntax.bad-name", lineno, name=lhs, suggestion=lhs[len(digits):] + digits)

    # Two things side by side inside brackets with nothing between them.
    assigned = _assigned_names(code)
    depth = 0
    for (k1, t1), (k2, t2) in zip(tokens, tokens[1:]):
        if k1 == "OP" and t1 in _PAIRS:
            depth += 1
        elif k1 == "OP" and t1 in _CLOSERS:
            depth -= 1
        if depth <= 0 or "OP" in (k1, k2):
            continue
        if k1 == k2 == "NAME" and not keyword.iskeyword(t1) and not keyword.iskeyword(t2) and t1 not in assigned and t2 not in assigned:
            words = _words_run(tokens, t1)
            return _out("syntax.missing-quotes", lineno, text=words)
        if {k1, k2} <= {"STRING", "NAME", "NUMBER"} and not (k1 == k2 == "STRING") and not keyword.iskeyword(t1) and not keyword.iskeyword(t2):
            return _out("syntax.missing-comma", lineno, left=t1, right=t2)

    return _out("syntax.generic", lineno, offset=offset)


def _block_header(lines, lineno, offset):
    """Line number of the `...:` line whose block is missing, or None.

    Python points at the first line that should have been indented. When the program ends right
    after the header, it points past the end of the header line itself.

    A line right under a `...:` line can only be indented too little: any deeper indentation
    would have been accepted as its block. So the line above ending with a colon is enough."""
    if not isinstance(lineno, int) or not 0 < lineno <= len(lines):
        return None
    here = lines[lineno - 1]
    for i in range(lineno - 2, -1, -1):
        tokens, _ = _lex(lines[i])
        if not tokens:  # blank or comment only: Python skips these too
            continue
        if tokens[-1] == ("OP", ":"):
            return i + 1
        break
    tokens, _ = _lex(here)
    if tokens and tokens[-1] == ("OP", ":") and isinstance(offset, int) and offset > len(here.rstrip()):
        return lineno
    return None


def _words_run(tokens, first):
    """The run of consecutive NAME tokens starting at `first` (e.g. 'Hello world')."""
    words, started = [], False
    for kind, text in tokens:
        if not started and kind == "NAME" and text == first:
            started = True
        if started:
            if kind != "NAME":
                break
            words.append(text)
    return " ".join(words)


def typo_distance(a, b):
    """Optimal-string-alignment distance: insert, delete, replace, or swap two neighbours = 1.
    Swaps matter: `nmae`/`name` and `pritn`/`print` are the most common beginner typos, and
    difflib's similarity ratio scores them too low."""
    a, b = a.lower(), b.lower()
    prev2, prev = None, list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if prev2 is not None and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        prev2, prev = prev, cur
    return prev[len(b)]


def _called(code, name):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return False
    return any(
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == name
        for node in ast.walk(tree)
    )


def _closest(name, assigned, called=False):
    """Best typo candidate: allowed distance grows with length (1 for short names, 2 from 8 letters).

    Candidates are the learner's own names, a common builtin function when the unknown name is
    called (`pritn("x")`, never `print(num)` -> `sum`), and True/False/None when only the order of
    the letters differs (`Ture`; `Done` and `Nine` are words, not typos of None)."""
    limit = 1 if len(name) < 8 else 2
    candidates = set(assigned)
    if called:
        candidates |= COMMON_CALLS
    candidates |= {c for c in CONSTANTS if sorted(c.lower()) == sorted(name.lower())}
    best = None
    for cand in candidates:
        if cand == name or abs(len(cand) - len(name)) > limit:
            continue
        d = typo_distance(name, cand)
        if d <= limit:
            key = (d, 0 if cand in assigned else 1, cand)  # prefer the learner's own names
            if best is None or key < best:
                best = key
    return best[2] if best else None


def _name(name, code, lineno):
    if not name:
        return _out("name.undefined", lineno, name="?")
    assigned = _assigned_names(code)
    known = set(assigned) | BUILTIN_NAMES
    same_letters = sorted(k for k in known if k.lower() == name.lower() and k != name)
    if same_letters:
        return _out("name.case", lineno, name=name, suggestion=same_letters[0])
    if name in assigned:
        return _out("name.before-assign", lineno, name=name, line=assigned[name])
    close = _closest(name, assigned, called=_called(code, name))
    if close:
        return _out("name.typo", lineno, name=name, suggestion=close)
    if _used_as_call_argument(code, name) or name[:1].isupper():
        return _out("name.missing-quotes", lineno, name=name)
    return _out("name.undefined", lineno, name=name)


def _shadowed_builtin(code, line, lineno):
    assigned = _assigned_names(code)
    for name in sorted(set(assigned) & BUILTIN_NAMES):
        if re.search(r"\b" + re.escape(name) + r"\s*\(", line) and assigned[name] != lineno:
            return _out("type.shadowed-builtin", lineno, name=name, line=assigned[name])
    return None


# ------------------------------------------------------------------ runtime rules (v2)
_TEXT_CALLS = frozenset({"str", "input"})
_NUMBER_CALLS = frozenset({"int", "float", "len", "abs", "round", "sum"})
_TEXT_METHODS = frozenset({"upper", "lower", "title", "capitalize", "strip", "replace", "join"})
_NUMBER_METHODS = frozenset({"count", "find", "index"})
_ARITHMETIC = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv, ast.Mod, ast.Pow)
_DIVISIONS = (ast.Div, ast.FloorDiv, ast.Mod)
_A_NUMBER = ast.Constant(value=0)  # stands for "some number" (the variable of `for ... in range()`)


def _on_line(code, lineno):
    """(tree, nodes that start on the error line). An expression that spans lines reports the
    line it starts on."""
    if not isinstance(lineno, int):  # no line in the learner's program (e.g. raised inside a library)
        return None, []
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None, []
    return tree, [n for n in ast.walk(tree) if getattr(n, "lineno", None) == lineno]


def _src(code, node):
    segment = ast.get_source_segment(code, node)
    return " ".join(segment.split()) if segment else None


def _calls(node, names, assigned):
    """Is `node` a call of one of these builtins (and the learner has not reused the name)?"""
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in names
        and node.func.id not in assigned
    )


def _mentions(node, name):
    return any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(node))


def _bindings(tree, assigned):
    """{name: [value nodes]} for names that only ever get a value from a plain `name = value`
    (or as the variable of `for name in range(...)`). A name bound any other way (a parameter,
    `a, b = ...`, `for x in items`, an import, ...) is left out: what it holds is unknown."""
    values, plain = {}, set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and all(isinstance(t, ast.Name) for t in node.targets):
            for target in node.targets:
                values.setdefault(target.id, []).append(node.value)
                plain.add(id(target))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            values.setdefault(node.target.id, []).append(node.value)
            plain.add(id(node.target))
        elif isinstance(node, ast.AugAssign) and isinstance(node.target, ast.Name) and not isinstance(node.op, ast.Mult):
            plain.add(id(node.target))  # `x += 1` keeps what x is (`x *= "ab"` may not)
        elif isinstance(node, ast.For) and isinstance(node.target, ast.Name) and _calls(node.iter, {"range"}, assigned):
            values.setdefault(node.target.id, []).append(_A_NUMBER)
            plain.add(id(node.target))
    unknown = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)) and id(node) not in plain:
            unknown.add(node.id)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            unknown.add(node.name)
        elif isinstance(node, ast.arg):
            unknown.add(node.arg)
        elif isinstance(node, ast.alias):
            unknown.add((node.asname or node.name).split(".")[0])
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            unknown.update(node.names)
        elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and node.name:
            unknown.add(node.name)
    return {name: nodes for name, nodes in values.items() if name not in unknown}


def _kind(node, bindings, assigned, seen=()):
    """"text", "number" or None: what the expression is, as far as the source alone can tell."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, str):
            return "text"
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return "number"
        return None
    if isinstance(node, ast.JoinedStr):
        return "text"
    if isinstance(node, ast.Call):
        if _calls(node, _TEXT_CALLS, assigned):
            return "text"
        if _calls(node, _NUMBER_CALLS, assigned):
            return "number"
        if isinstance(node.func, ast.Attribute) and node.func.attr in _TEXT_METHODS:
            return "text"
        if isinstance(node.func, ast.Attribute) and node.func.attr in _NUMBER_METHODS:
            return "number"
        return None
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        return "number" if _kind(node.operand, bindings, assigned, seen) == "number" else None
    if isinstance(node, ast.BinOp):
        left = _kind(node.left, bindings, assigned, seen)
        right = _kind(node.right, bindings, assigned, seen)
        if left == right == "number" and isinstance(node.op, _ARITHMETIC):
            return "number"
        if left == right == "text" and isinstance(node.op, ast.Add):
            return "text"
        if isinstance(node.op, ast.Mult) and {left, right} == {"text", "number"}:
            return "text"
        return None
    if isinstance(node, ast.Name):
        if node.id in seen or node.id not in bindings:
            return None
        # `total = total + 1` says nothing new about total; every other assignment must agree.
        kinds = {
            _kind(value, bindings, assigned, seen + (node.id,))
            for value in bindings[node.id]
            if not _mentions(value, node.id)
        }
        return kinds.pop() if len(kinds) == 1 else None
    return None


def _operands(node, ops):
    """(left, right) if `node` is `left <op> right` or `left <op>= right` with one of `ops`."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, ops):
        return node.left, node.right
    if isinstance(node, ast.AugAssign) and isinstance(node.op, ops):
        return node.target, node.value
    return None


def _text_plus_number(code, lineno):
    tree, nodes = _on_line(code, lineno)
    if not nodes:
        return None
    assigned = _assigned_names(code)
    bindings = _bindings(tree, assigned)
    for node in nodes:
        pair = _operands(node, (ast.Add,))
        if not pair:
            continue
        kinds = [_kind(side, bindings, assigned) for side in pair]
        if set(kinds) != {"text", "number"}:
            continue
        text, number = pair if kinds[0] == "text" else pair[::-1]
        text_src, number_src = _src(code, text), _src(code, number)
        if text_src and number_src:
            return _out("type.text-plus-number", lineno, text=text_src, number=number_src)
    return None


def _zero_division(code, lineno):
    tree, nodes = _on_line(code, lineno)
    if not nodes:
        return None
    assigned = _assigned_names(code)
    bindings = _bindings(tree, assigned)
    divisors = set()
    for node in nodes:
        pair = _operands(node, _DIVISIONS)
        if not pair:
            continue
        left, right = pair
        if isinstance(node.op, ast.Mod) and _kind(left, bindings, assigned) == "text":
            continue  # "%d items" % n is formatting, not division
        if isinstance(right, ast.Constant) and isinstance(right.value, (int, float)) and right.value != 0:
            continue  # dividing by 2 cannot be the problem
        divisors.add(_src(code, right))
    if len(divisors) != 1 or None in divisors:
        return None  # no division here, or several and the source cannot say which one
    return _out("runtime.zero-division", lineno, divisor=divisors.pop())


def _not_a_number(code, lineno):
    tree, nodes = _on_line(code, lineno)
    if not nodes:
        return None
    assigned = _assigned_names(code)
    bindings = _bindings(tree, assigned)
    found = set()
    for node in nodes:
        if not _calls(node, {"int", "float"}, assigned) or len(node.args) != 1 or node.keywords:
            continue  # int("ff", 16) is another story
        arg = node.args[0]
        if isinstance(arg, ast.Starred) or _kind(arg, bindings, assigned) == "number":
            continue  # int(3.7) and int(float(x)) cannot be what failed
        found.add((node.func.id, _src(code, arg)))
    if len(found) != 1:
        return None
    func, value = found.pop()
    if not value:
        return None
    return _out("value.not-an-int" if func == "int" else "value.not-a-float", lineno, value=value)
