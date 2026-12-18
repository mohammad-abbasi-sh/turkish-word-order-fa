#!/usr/bin/env python3
"""Turkish word-order checker for Persian speakers (zero-dependency, stdlib only).

Turkish and Persian are both broadly SOV, so learners assume the sentence
skeleton transfers. It does not: the adjective precedes the noun (no ezafe),
numbers take a singular noun, the question particle is a separate word with
its own harmony, `değil` follows the predicate, `var/yok` close the clause,
postpositions follow their noun, and the question word sits immediately
before the verb. Agents "correcting" learner Turkish from memory miss these
deterministic points; this tool checks them mechanically.

Conservative by design: only known vocabulary is judged, unknown words are
never flagged, and inverted (devrik) literary order is out of scope.
"""
import argparse
import json
import random
import re
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
VOWELS = "aeıioöuü"
BACK = set("aıou")
VOICELESS = set("çfhkpsşt")

with open(DATA / "vocab.json", encoding="utf-8") as fh:
    VOCAB = json.load(fh)

PRONOUNS = set(VOCAB["pronouns"])
NUMBERS = set(VOCAB["numbers"])
QUANT_SING = set(VOCAB["quantifiers_singular"])
ADJECTIVES = set(VOCAB["adjectives"])
NOUNS = set(VOCAB["nouns"])
POSTPOSITIONS = set(VOCAB["postpositions"])
QUESTION_WORDS = set(VOCAB["question_words"])


def tr_lower(s):
    return s.replace("İ", "i").replace("I", "ı").lower()


def last_vowel(word):
    for ch in reversed(word):
        if ch in VOWELS:
            return ch
    return None


def four_way(word):
    """ı/i/u/ü harmony vowel for a word."""
    v = last_vowel(word)
    if v in "aı":
        return "ı"
    if v in "ei":
        return "i"
    if v in "ou":
        return "u"
    return "ü"


def two_way(word):
    return "a" if last_vowel(word) in BACK else "e"


# ---------------------------------------------------------------- verb forms
SOFTEN = {"git": "gid", "et": "ed", "kaybet": "kaybed"}


def _present(stem, negative=False):
    if negative:
        base = stem + "m" + four_way(stem) + "yor"
    elif stem == "ye":
        base = "yiyor"
    elif stem in SOFTEN:
        base = SOFTEN[stem] + four_way(stem) + "yor"
    elif stem[-1] in VOWELS:
        base = stem[:-1] + four_way(stem[:-1] or stem) + "yor"
    else:
        base = stem + four_way(stem) + "yor"
    v = four_way(base)
    return [base + v + "m", base + "s" + v + "n", base,
            base + v + "z", base + "s" + v + "n" + v + "z", base + "lar"]


def _past(stem, negative=False):
    if negative:
        base = stem + "m" + two_way(stem)
        d = "d"
    else:
        base = stem
        d = "t" if stem[-1] in VOICELESS else "d"
    v = four_way(base)
    core = base + d + v
    return [core + "m", core + "n", core, core + "k",
            core + "n" + v + "z", core + "lar"]


def _future(stem, negative=False):
    if negative:
        base = stem + "m" + two_way(stem) + "y"
    elif stem == "ye":
        base = "yiy"
    elif stem in SOFTEN:
        base = SOFTEN[stem]
    else:
        base = stem + ("y" if stem[-1] in VOWELS else "")
    a = two_way(stem)
    core = base + a + "cak" if a == "a" else base + "ecek"
    if a == "a":
        return [core[:-1] + "ğım", core + "sın", core, core[:-1] + "ğız",
                core + "sınız", core + "lar"]
    return [core[:-1] + "ğim", core + "sin", core, core[:-1] + "ğiz",
            core + "siniz", core + "ler"]


def build_verb_forms():
    """form -> (stem, tense, person, negative_form, is_negative)"""
    forms = {}
    for stem in VOCAB["verb_stems"]:
        for tense, gen in (("present", _present), ("past", _past),
                           ("future", _future)):
            pos, neg = gen(stem), gen(stem, negative=True)
            for person in range(6):
                forms[pos[person]] = (stem, tense, person, neg[person], False)
                forms[neg[person]] = (stem, tense, person, neg[person], True)
        forms.setdefault(stem, (stem, "imperative", 1, stem + "me", False))
    for form in VOCAB["aorist_forms"]:
        forms.setdefault(form, (form, "aorist", 2, form, False))
    return forms


VERB_FORMS = build_verb_forms()

PARTICLE_BASES = ("mı", "mi", "mu", "mü")
PARTICLE_FORMS = {}
for _b in PARTICLE_BASES:
    _v = _b[1]
    for _person, _suf in enumerate(
            ["y" + _v + "m", "s" + _v + "n", "", "y" + _v + "z",
             "s" + _v + "n" + _v + "z", "lar" if _v in "ıu" else "ler"]):
        PARTICLE_FORMS[_b + _suf] = (_b, _person)


def expected_particle(prev_word, person):
    v = last_vowel(prev_word)
    base = {"a": "mı", "ı": "mı", "e": "mi", "i": "mi",
            "o": "mu", "u": "mu", "ö": "mü", "ü": "mü"}[v]
    for form, (b, p) in PARTICLE_FORMS.items():
        if b == base and p == person:
            return form
    return base


# ------------------------------------------------------------------- parsing
def tokenize(sentence):
    cleaned = sentence.strip().strip(".!?…")
    return [tr_lower(t.strip(",;:\"'()«»")) for t in cleaned.split()
            if t.strip(",;:\"'()«»")]


def is_verb(tok):
    return tok in VERB_FORMS


def is_plural_noun(tok):
    for suf in ("lar", "ler"):
        if tok.endswith(suf) and tok[:-3] in NOUNS:
            return tok[:-3]
    return None


def is_noun(tok):
    return tok in NOUNS or is_plural_noun(tok) is not None


def sentence_case(tokens, original):
    if not tokens:
        return ""
    out = list(tokens)
    first = out[0]
    out[0] = first[0].replace("i", "İ").upper() + first[1:]
    end = "?" if original.strip().endswith("?") else "."
    return " ".join(out) + end


class Issue:
    def __init__(self, rule, message, fix_tokens=None):
        self.rule = rule
        self.message = message
        self.fix_tokens = fix_tokens

    def __repr__(self):
        return f"<{self.rule}: {self.message}>"


RULES = {
    "TWO-01": "Finite verb is not clause-final (Turkish is verb-final; "
              "Persian colloquial/English SVO order does not transfer).",
    "TWO-02": "Adjective after the noun (ezafe order). Turkish: adjective + noun.",
    "TWO-03": "Plural noun after a number/quantifier. Turkish keeps it singular: iki kitap.",
    "TWO-04": "Question particle mı/mi/mu/mü is attached, misplaced, or in the wrong harmony.",
    "TWO-05": "değil must follow the predicate, and never follows a finite verb.",
    "TWO-06": "var/yok close the clause: Evde kitap var.",
    "TWO-07": "Postposition before its noun (Persian preposition habit). Turkish: noun + postposition.",
    "TWO-08": "Question word must sit immediately before the verb: Sen ne yapıyorsun?",
    "TWO-09": "bir after the noun. Turkish: bir kitap (bir precedes).",
    "TWO-10": "çok/daha/en after the adjective. Turkish: çok güzel, daha güzel, en güzel.",
    "TWO-11": "hiç with a positive verb in a statement. Turkish: hiç + negative verb.",
    "TWO-12": "Pluralised adjective before a noun. Turkish adjectives do not take -lar/-ler.",
}

CLAUSE_JOINERS = {"ve", "ama", "fakat", "çünkü", "sonra", "önce", "hem"}


def check(sentence):
    """Return a list of Issue for one sentence (conservative, vocab-bound)."""
    toks = tokenize(sentence)
    issues = []
    n = len(toks)
    if n == 0:
        return issues
    is_question = sentence.strip().endswith("?")

    # TWO-04a: attached question particle, e.g. geliyormusun
    for i, tok in enumerate(toks):
        for pform in sorted(PARTICLE_FORMS, key=len, reverse=True):
            if tok.endswith(pform) and len(tok) > len(pform) + 3:
                stem_part = tok[: -len(pform)]
                if stem_part in VERB_FORMS:
                    fixed = toks[:i] + [stem_part, pform] + toks[i + 1:]
                    issues.append(Issue(
                        "TWO-04",
                        f"'{tok}' writes the question particle attached; "
                        f"it is a separate word: '{stem_part} {pform}'.",
                        fixed))
                    return issues + check(sentence_case(fixed, sentence))

    # TWO-04b/c: particle harmony / initial particle
    for i, tok in enumerate(toks):
        if tok in PARTICLE_FORMS:
            base, person = PARTICLE_FORMS[tok]
            if i == 0:
                fixed = toks[1:] + [tok]
                issues.append(Issue(
                    "TWO-04",
                    f"Question particle '{tok}' cannot open the sentence; "
                    "it follows the predicate.",
                    fixed))
            else:
                expected = expected_particle(toks[i - 1], person)
                if expected != tok:
                    fixed = toks[:i] + [expected] + toks[i + 1:]
                    issues.append(Issue(
                        "TWO-04",
                        f"After '{toks[i-1]}' the particle is '{expected}', "
                        f"not '{tok}' (vowel harmony).",
                        fixed))

    # TWO-03: plural after number / quantifier
    for i in range(n - 1):
        if toks[i] in NUMBERS or toks[i] in QUANT_SING or toks[i].isdigit():
            stem = is_plural_noun(toks[i + 1])
            if stem:
                fixed = toks[: i + 1] + [stem] + toks[i + 2:]
                issues.append(Issue(
                    "TWO-03",
                    f"After '{toks[i]}' the noun stays singular: "
                    f"'{toks[i]} {stem}', not '{toks[i]} {toks[i+1]}'.",
                    fixed))

    # TWO-12: pluralised adjective before noun
    for i in range(n - 1):
        for suf in ("lar", "ler"):
            if toks[i].endswith(suf) and toks[i][:-3] in ADJECTIVES \
                    and is_noun(toks[i + 1]):
                fixed = toks[:i] + [toks[i][:-3]] + toks[i + 1:]
                issues.append(Issue(
                    "TWO-12",
                    f"Adjective '{toks[i]}' cannot take -{suf} before a noun: "
                    f"'{toks[i][:-3]} {toks[i+1]}'.",
                    fixed))

    # TWO-02: noun + adjective + verb  (noun+adj at end is a predicate: OK)
    for i in range(n - 2):
        if toks[i] in NOUNS and toks[i + 1] in ADJECTIVES \
                and is_verb(toks[i + 2]):
            fixed = toks[:i] + [toks[i + 1], toks[i]] + toks[i + 2:]
            issues.append(Issue(
                "TWO-02",
                f"'{toks[i]} {toks[i+1]}' is Persian ezafe order; Turkish "
                f"puts the adjective first: '{toks[i+1]} {toks[i]}'.",
                fixed))

    # TWO-09: noun + bir + verb
    for i in range(n - 2):
        if toks[i] in NOUNS and toks[i + 1] == "bir" and is_verb(toks[i + 2]):
            fixed = toks[:i] + ["bir", toks[i]] + toks[i + 2:]
            issues.append(Issue(
                "TWO-09",
                f"'{toks[i]} bir' reverses the article; Turkish: "
                f"'bir {toks[i]}'.",
                fixed))

    # TWO-10: adjective + çok/daha/en
    for i in range(n - 1):
        if toks[i] in ADJECTIVES and toks[i + 1] in ("çok", "daha", "en"):
            fixed = toks[:i] + [toks[i + 1], toks[i]] + toks[i + 2:]
            issues.append(Issue(
                "TWO-10",
                f"'{toks[i]} {toks[i+1]}' is Persian order; Turkish: "
                f"'{toks[i+1]} {toks[i]}'.",
                fixed))

    # TWO-05: değil placement / verb + değil
    for i, tok in enumerate(toks):
        if tok != "değil":
            continue
        if i > 0 and is_verb(toks[i - 1]):
            stem, tense, person, neg_form, is_neg = VERB_FORMS[toks[i - 1]]
            if not is_neg and tense != "imperative":
                fixed = toks[: i - 1] + [neg_form] + toks[i + 1:]
                issues.append(Issue(
                    "TWO-05",
                    f"A finite verb cannot take 'değil'; negate the verb: "
                    f"'{neg_form}', not '{toks[i-1]} değil'.",
                    fixed))
        elif i < n - 1 and toks[i + 1] not in PARTICLE_FORMS \
                and toks[i + 1] not in CLAUSE_JOINERS:
            rest = toks[:i] + toks[i + 1:]
            # keep a trailing question particle last
            if rest and rest[-1] in PARTICLE_FORMS:
                fixed = rest[:-1] + ["değil", rest[-1]]
            else:
                fixed = rest + ["değil"]
            issues.append(Issue(
                "TWO-05",
                "'değil' follows the predicate it negates, it does not "
                "precede it.",
                fixed))

    # TWO-06: var/yok not clause-final
    for i, tok in enumerate(toks):
        if tok in ("var", "yok") and i < n - 1 \
                and toks[i + 1] not in PARTICLE_FORMS \
                and toks[i + 1] not in CLAUSE_JOINERS \
                and toks[i + 1] != "olan":
            rest = toks[:i] + toks[i + 1:]
            if rest and rest[-1] in PARTICLE_FORMS:
                fixed = rest[:-1] + [tok, rest[-1]]
            else:
                fixed = rest + [tok]
            issues.append(Issue(
                "TWO-06",
                f"'{tok}' closes the clause: it belongs at the end.",
                fixed))

    # TWO-07: postposition before its noun/pronoun
    for i in range(n - 1):
        if toks[i] in POSTPOSITIONS and (is_noun(toks[i + 1])
                                         or toks[i + 1] in PRONOUNS) \
                and (i == 0 or is_verb(toks[i - 1])
                     or toks[i - 1] in PRONOUNS):
            fixed = toks[:i] + [toks[i + 1], toks[i]] + toks[i + 2:]
            issues.append(Issue(
                "TWO-07",
                f"'{toks[i]} {toks[i+1]}' is Persian preposition order; "
                f"Turkish: '{toks[i+1]} {toks[i]}'.",
                fixed))

    # TWO-11: hiç + positive verb (statement)
    if "hiç" in toks and not is_question:
        for tok in toks:
            if is_verb(tok):
                stem, tense, person, neg_form, is_neg = VERB_FORMS[tok]
                if not is_neg and tense not in ("imperative", "aorist"):
                    fixed = [neg_form if t == tok else t for t in toks]
                    issues.append(Issue(
                        "TWO-11",
                        f"'hiç' needs a negative verb in a statement: "
                        f"'hiç {neg_form}', not 'hiç {tok}'.",
                        fixed))
                break

    # TWO-08: question word not immediately before the verb
    verb_idx = [i for i, t in enumerate(toks) if is_verb(t)]
    if verb_idx:
        v = verb_idx[-1]
        for i, tok in enumerate(toks):
            if tok not in QUESTION_WORDS or i == v - 1:
                continue
            if tok == "kim" and i == 0:
                continue  # subject question: Kim kitabı okudu?
            if tok == "hangi" and i + 1 < n and not is_verb(toks[i + 1]):
                continue  # hangi + noun is a phrase (kitabı, evi, ...)
            if tok == "kaç" and i + 1 < n and (toks[i + 1] == "tane"
                                               or is_noun(toks[i + 1])):
                continue  # kaç kitap / kaç tane is a phrase
            if tok == "ne" and i + 1 < n and toks[i + 1] in ("zaman", "kadar"):
                continue  # ne zaman / ne kadar is a phrase
            if i > v:
                fixed = toks[:i] + toks[i + 1:]
                fixed = fixed[:v] + [tok] + fixed[v:]
            else:
                fixed = toks[:i] + toks[i + 1:]
                fixed = fixed[: v - 1] + [tok] + fixed[v - 1:]
            issues.append(Issue(
                "TWO-08",
                f"Question word '{tok}' sits immediately before the verb: "
                f"'... {tok} {toks[v]}'.",
                fixed))
            break

    # TWO-01: finite verb not clause-final (checked last: other rules
    # often explain the same sentence more precisely)
    if not issues:
        for i, tok in enumerate(toks):
            if not is_verb(tok) or VERB_FORMS[tok][1] == "imperative":
                continue
            rest = toks[i + 1:]
            if not rest:
                continue
            if rest[0] in PARTICLE_FORMS or rest[0] in CLAUSE_JOINERS:
                continue
            if all(t in PARTICLE_FORMS for t in rest):
                continue
            fixed = toks[:i] + rest + [tok]
            if fixed and fixed[-2] in PARTICLE_FORMS:
                fixed = fixed[:-2] + [tok, fixed[-2]]
            issues.append(Issue(
                "TWO-01",
                f"Verb '{tok}' must close the clause; what follows it "
                f"('{' '.join(rest)}') belongs before the verb.",
                fixed))
            break

    return issues


def fix(sentence):
    """Apply fixes until clean (max 5 passes); return corrected sentence."""
    current = sentence
    for _ in range(5):
        issues = check(current)
        fixable = [i for i in issues if i.fix_tokens]
        if not fixable:
            break
        current = sentence_case(fixable[0].fix_tokens, current)
    return current


def load_pairs():
    with open(DATA / "sentences.json", encoding="utf-8") as fh:
        return json.load(fh)["pairs"]


# ----------------------------------------------------------------------- CLI
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Turkish word-order checker for Persian speakers")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check", help="check one sentence")
    p.add_argument("sentence")
    p = sub.add_parser("fix", help="print the corrected sentence")
    p.add_argument("sentence")
    sub.add_parser("rules", help="list the 12 rules")
    p = sub.add_parser("quiz", help="one practice item from the pair bank")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--reveal", action="store_true")
    p = sub.add_parser("anki", help="export the pair bank as Anki TSV")
    p.add_argument("path")
    args = parser.parse_args(argv)

    if args.cmd == "check":
        issues = check(args.sentence)
        if not issues:
            print("OK — no word-order error found.")
            return 0
        for issue in issues:
            print(f"{issue.rule}: {issue.message}")
        print("Fix:", fix(args.sentence))
        return 1
    if args.cmd == "fix":
        print(fix(args.sentence))
        return 0
    if args.cmd == "rules":
        for rule, text in RULES.items():
            print(f"{rule}: {text}")
        return 0
    if args.cmd == "quiz":
        pairs = load_pairs()
        rng = random.Random(args.seed)
        pair = rng.choice(pairs)
        print("درستش کن (fix the word order):")
        print(pair["wrong"])
        print("Hint:", pair["rule"], "—", RULES[pair["rule"]])
        if args.reveal:
            print("Answer:", pair["correct"])
            print(pair["fa"])
        return 0
    if args.cmd == "anki":
        pairs = load_pairs()
        with open(args.path, "w", encoding="utf-8") as fh:
            for pair in pairs:
                fh.write(f"{pair['wrong']}\t{pair['correct']} "
                         f"({pair['rule']}) — {pair['fa']}\n")
        print(f"Wrote {len(pairs)} cards to {args.path}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
