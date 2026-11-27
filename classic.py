"""
Étape 2 : raisonnement en logique classique (chaînage avant sur clauses de Horn).

Le moteur est volontairement court et explicable :
  - match()          : unification d'une prémisse avec un fait
  - solve()          : trouve toutes les substitutions satisfaisant les prémisses
  - forward_chain()  : applique les règles jusqu'au point fixe, en gardant les justifications
  - explain()        : affiche l'arbre de preuve d'une conclusion
  - missing_premises(): explique pourquoi une conclusion n'a PAS été obtenue
"""


def is_var(t):
    return isinstance(t, str) and t.startswith("?")


def match(premise, fact, binding):
    """Unifie une prémisse avec un fait. Retourne la substitution étendue ou None."""
    if len(premise) != len(fact):
        return None
    b = dict(binding)
    for p, f in zip(premise, fact):
        if is_var(p):
            if p in b:
                if b[p] != f:
                    return None
            else:
                b[p] = f
        elif p != f:
            return None
    return b


def solve(premises, facts, binding, used):
    """Générateur : toutes les (substitution, faits utilisés) qui satisfont les prémisses."""
    if not premises:
        yield binding, used
        return
    first, rest = premises[0], premises[1:]
    for f in facts:
        b = match(first, f, binding)
        if b is not None:
            yield from solve(rest, facts, b, used + [f])


def substitute(atom, binding):
    return tuple(binding.get(t, t) if is_var(t) else t for t in atom)


def forward_chain(base_facts, rules):
    """
    Chaînage avant jusqu'au point fixe.
    Retourne (faits, justifications) ; justifications[fait] = liste de (nom_regle, faits_utilises).
    """
    facts = set(base_facts)
    justif = {f: [("FAIT", ())] for f in facts}
    changed = True
    while changed:
        changed = False
        snapshot = list(facts)
        for name, premises, conclusion, _desc in rules:
            for binding, used in solve(premises, snapshot, {}, []):
                new = substitute(conclusion, binding)
                entry = (name, tuple(used))
                if new not in facts:
                    facts.add(new)
                    justif[new] = [entry]
                    changed = True
                elif entry not in justif[new]:
                    justif[new].append(entry)
    return facts, justif


# ----------------------------------------------------------------------
# Affichage et justification
# ----------------------------------------------------------------------
def fmt(fact):
    return f"{fact[0]}({', '.join(str(a) for a in fact[1:])})"


def explain(fact, justif, indent=0):
    """Arbre de preuve : quelle règle a produit le fait, à partir de quels faits."""
    pad = "    " * indent
    name, used = justif[fact][0]
    if name == "FAIT":
        return [f"{pad}{fmt(fact)}   [fait de base]"]
    lines = [f"{pad}{fmt(fact)}   <= règle {name}"]
    for u in used:
        lines.extend(explain(u, justif, indent + 1))
    return lines


def missing_premises(rules, predicate, student, spec, facts):
    """
    Pour comprendre une conclusion absente : parmi les règles qui concluent
    predicate(student, spec), retourne (nom_regle, prémisses manquantes) pour
    celle qui en manque le moins.
    """
    best = None
    for name, premises, conclusion, _desc in rules:
        if conclusion[0] != predicate or conclusion[2] != spec:
            continue
        grounded = [substitute(p, {"?x": student}) for p in premises]
        missing = [g for g in grounded if g not in facts]
        if best is None or len(missing) < len(best[1]):
            best = (name, missing)
    return best


def run_student(profile, rules, profile_to_facts, specialites):
    """Raisonne sur un étudiant et retourne un dictionnaire de résultats."""
    base = profile_to_facts(profile)
    facts, justif = forward_chain(base, rules)
    x = profile["id"]
    accessibles = [s for s in specialites if ("accessible", x, s) in facts]
    recommandees = [s for s in specialites if ("recommande", x, s) in facts]
    return {
        "profil": profile,
        "base": base,
        "facts": facts,
        "justif": justif,
        "accessibles": accessibles,
        "recommandees": recommandees,
        "orientable": ("orientable", x) in facts,
    }
