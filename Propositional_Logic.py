import re
import sys
from itertools import product

def ask(prompt):
    value = input(prompt)
    if not sys.stdin.isatty():
        print(value)  # echo piped input so the run reads like a terminal session
    return value.strip()

# ---------- parser: ~ (not), & (and), | (or), -> (implies), <-> (iff) ----------
TOKEN = re.compile(r"\s*(<->|<=>|⇔|↔|->|=>|→|[~¬!&∧|∨()]|[A-Za-z_]\w*)")
SYMBOL_FOR = {"<=>": "<->", "⇔": "<->", "↔": "<->", "=>": "->", "→": "->",
              "¬": "~", "!": "~", "∧": "&", "∨": "|"}

def tokenize(text):
    tokens, pos = [], 0
    text = text.strip()
    while pos < len(text):
        match = TOKEN.match(text, pos)
        if not match:
            raise ValueError(f"Unexpected character: {text[pos]!r}")
        tokens.append(SYMBOL_FOR.get(match.group(1), match.group(1)))
        pos = match.end()
    return tokens

def parse(text):
    tokens = tokenize(text)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take(expected=None):
        nonlocal pos
        token = peek()
        if token is None or (expected and token != expected):
            raise ValueError(f"Expected {expected or 'more input'} in {text!r}")
        pos += 1
        return token

    def iff():                      # lowest precedence
        left = implies()
        while peek() == "<->":
            take(); left = ("<->", left, implies())
        return left

    def implies():                  # right-associative
        left = disjunction()
        if peek() == "->":
            take(); return ("->", left, implies())
        return left

    def disjunction():
        left = conjunction()
        while peek() == "|":
            take(); left = ("|", left, conjunction())
        return left

    def conjunction():
        left = negation()
        while peek() == "&":
            take(); left = ("&", left, negation())
        return left

    def negation():
        if peek() == "~":
            take(); return ("~", negation())
        if peek() == "(":
            take(); inner = iff(); take(")"); return inner
        name = take()
        if not (name[0].isalpha() or name[0] == "_"):
            raise ValueError(f"Expected a symbol, got {name!r}")
        return name

    tree = iff()
    if peek() is not None:
        raise ValueError(f"Unexpected {peek()!r} in {text!r}")
    return tree

def symbols(tree):
    if isinstance(tree, str):
        return set() if tree in ("True", "False") else {tree}
    return set().union(*(symbols(part) for part in tree[1:]))

def pl_true(tree, model):
    if isinstance(tree, str):
        return {"True": True, "False": False}.get(tree, model.get(tree))
    op, *args = tree
    values = [pl_true(arg, model) for arg in args]
    if op == "~": return not values[0]
    if op == "&": return values[0] and values[1]
    if op == "|": return values[0] or values[1]
    if op == "->": return (not values[0]) or values[1]
    return values[0] == values[1]                     # <->

# ---------- truth-table enumeration ----------
def tt_entails(kb, query, names):
    """KB entails query iff query is true in every model where KB is true."""
    for values in product((False, True), repeat=len(names)):
        model = dict(zip(names, values))
        if pl_true(kb, model) and not pl_true(query, model):
            return False, model                        # countermodel
    return True, None

def bit(value):
    return 1 if value else 0

print("Operators: ~ not, & and, | or, -> implies, <-> iff")
kb_text = ask("KB sentences (separate with commas): ")
query_texts = [q for q in ask("Queries (separate with commas): ").split(",") if q.strip()]

sentences = [parse(s) for s in kb_text.split(",") if s.strip()]
kb = sentences[0]
for sentence in sentences[1:]:
    kb = ("&", kb, sentence)
queries = [parse(q) for q in query_texts]
names = sorted(symbols(kb).union(*(symbols(q) for q in queries)))

header = " ".join(names) + " | KB | " + " | ".join(f"Q{i + 1}" for i in range(len(queries)))
print("\n" + header)
for values in product((False, True), repeat=len(names)):
    model = dict(zip(names, values))
    row = " ".join(str(bit(v)).rjust(len(n)) for n, v in zip(names, values))
    cells = " | ".join(str(bit(pl_true(q, model))).rjust(len(f"Q{i + 1}"))
                       for i, q in enumerate(queries))
    print(f"{row} |  {bit(pl_true(kb, model))} | {cells}")

print()
for i, (text, query) in enumerate(zip(query_texts, queries), start=1):
    result, counter = tt_entails(kb, query, names)
    if result:
        print(f"Q{i}: KB entails {text.strip()}: Yes")
    else:
        shown = ", ".join(f"{n}={bit(v)}" for n, v in counter.items())
        print(f"Q{i}: KB entails {text.strip()}: No (countermodel {shown})")