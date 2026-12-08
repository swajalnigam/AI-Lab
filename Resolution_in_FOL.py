def negate(literal):
    return literal[1:] if literal.startswith("~") else "~" + literal

def resolvents(left, right):
    """All clauses formed by cancelling one complementary literal pair."""
    for literal in sorted(left):
        if negate(literal) in right:
            yield (left - {literal}) | (right - {negate(literal)})

def show(clause):
    return " v ".join(sorted(clause, key=lambda l: l.lstrip("~"))) if clause else "{} (empty clause)"

# Clause form. Universal rules are instantiated (x/Anil, y/Peanuts) for this proof.
kb = [
    ({"~Alive(Anil)", "~Killed(Anil)"},                         "Alive(x) -> ~Killed(x)"),
    ({"~Eats(Anil,Peanuts)", "Killed(Anil)", "Food(Peanuts)"},  "Eats(x,y) ^ ~Killed(x) -> Food(y)"),
    ({"~Food(Peanuts)", "Likes(John,Peanuts)"},                 "Food(x) -> Likes(John,x)"),
    ({"Eats(Anil,Peanuts)"},                                    "fact"),
    ({"Alive(Anil)"},                                           "fact"),
]
query = "Likes(John,Peanuts)"

clauses = [frozenset(c) for c, _ in kb] + [frozenset({negate(query)})]
parents = {}
print("Clauses:")
for i, (clause, source) in enumerate(kb, start=1):
    print(f"  C{i}: {show(clause)}    [{source}]")
print(f"  C{len(clauses)}: {show(clauses[-1])}    [negated query]")

# Set-of-support resolution: every step uses the negated query or a clause derived from it.
support = [len(clauses) - 1]
found = None
while support and found is None:
    i = support.pop(0)
    for j in range(len(clauses)):
        for new in resolvents(clauses[i], clauses[j]):
            if new in clauses:
                continue
            clauses.append(frozenset(new))
            parents[len(clauses) - 1] = (i, j)
            support.append(len(clauses) - 1)
            if not new:
                found = len(clauses) - 1
                break
        if found is not None:
            break

def proof(k):
    if k in parents:
        a, b = parents[k]
        yield from proof(a)
        yield from proof(b)
        yield k

if found is None:
    print("No contradiction: the query is not entailed.")
else:
    print("Resolution steps:")
    steps = list(dict.fromkeys(proof(found)))
    label = {k: k + 1 for k in range(len(kb) + 1)}  # original clauses keep C1..C6
    for n, k in enumerate(steps, start=len(kb) + 2):
        label[k] = n
    for k in steps:
        a, b = parents[k]
        print(f"  C{label[a]} + C{label[b]} => C{label[k]}: {show(clauses[k])}")
    print(f"Empty clause derived, so {query} is entailed.")