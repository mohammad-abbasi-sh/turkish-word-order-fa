# turkish-word-order-fa

**Turkish sentence word order for Persian speakers — checked deterministically, not guessed.**

Persian and Turkish are both broadly SOV, so learners assume the sentence
skeleton transfers. It does not: Persian puts the adjective after the noun
(کتابِ خوب), the preposition before it (با دوست), and keeps plurals after
numbers. Turkish does the opposite on every point — and agents "correcting"
learner Turkish from memory miss exactly these mechanical rules.

This repo is an Agent Skill plus a zero-dependency Python tool that checks
12 word-order rules (TWO-01..TWO-12), fixes them mechanically, and ships a
32-pair practice bank with Persian glosses, a quiz mode and an Anki export.
It is the fourth Turkish pillar after
[turkish-verbs-fa](https://github.com/mohammad-abbasi-sh/turkish-verbs-fa)
(verbs), [turkish-nouns-fa](https://github.com/mohammad-abbasi-sh/turkish-nouns-fa)
(nouns) and
[turkish-postpositions-fa](https://github.com/mohammad-abbasi-sh/turkish-postpositions-fa)
(postpositions): the sentence itself.

## Before / after

```text
$ python3 turkish_word_order.py check "Ben gidiyorum okula."
TWO-01: Verb 'gidiyorum' must close the clause; what follows it ('okula') belongs before the verb.
Fix: Ben okula gidiyorum.

$ python3 turkish_word_order.py check "İki kitaplar aldım."
TWO-03: After 'iki' the noun stays singular: 'iki kitap', not 'iki kitaplar'.
Fix: İki kitap aldım.

$ python3 turkish_word_order.py check "Geliyormusun?"
TWO-04: 'geliyormusun' writes the question particle attached; it is a separate word: 'geliyor musun'.
Fix: Geliyor musun?
```

## The 12 rules

| Rule | Trap | Wrong → right |
|---|---|---|
| TWO-01 | Verb not clause-final | Ben gidiyorum okula → Ben okula gidiyorum |
| TWO-02 | Adjective after noun (ezafe) | kitap güzel → güzel kitap |
| TWO-03 | Plural after number/çok | iki kitaplar → iki kitap |
| TWO-04 | Particle attached / wrong harmony | geliyormusun → geliyor musun |
| TWO-05 | değil misplaced / after verb | gidiyor değil → gitmiyor |
| TWO-06 | var/yok not final | evde var kitap → evde kitap var |
| TWO-07 | Postposition before noun | ile arkadaş → arkadaş ile |
| TWO-08 | Question word not pre-verbal | ne sen yapıyorsun → sen ne yapıyorsun |
| TWO-09 | bir after noun | kitap bir aldım → bir kitap aldım |
| TWO-10 | çok/daha/en after adjective | ev güzel çok → ev çok güzel |
| TWO-11 | hiç + positive verb | hiç gidiyorum → hiç gitmiyorum |
| TWO-12 | Pluralised adjective | büyükler evler → büyük evler |

Conservative by design: only known vocabulary (88 verb stems with generated
present/past/future forms, 136 nouns, 77 adjectives) is judged, unknown
words are never flagged, predicate adjectives (`Ev büyük.`), subject
questions (`Kim kitabı okudu?`) and adverbial `Sonra eve gittim.` stay
clean, and inverted literary order (devrik cümle) is out of scope.

## Why this exists (the gap)

Turkish writing skills exist — turkish-native (translationese removal) and
turkish-anti-ai-skill (humanizer/TDK style) — but neither is a deterministic
learner-sentence checker, and neither explains anything in Persian.
Grammar-correction research (GECTurk) targets native-speaker writing
errors, not the Persian-transfer traps. No agent skill, CLI or practice
bank checked Turkish word order for Persian speakers; this fills that lane.

## Install

### Claude Code

```bash
git clone https://github.com/mohammad-abbasi-sh/turkish-word-order-fa
cp -r turkish-word-order-fa/skills/turkish-word-order-fa ~/.claude/skills/
```

### Claude.ai

Upload `turkish-word-order-fa-skill.zip` (built from
`skills/turkish-word-order-fa/`) in Settings → Skills.

### Cursor

Copy `cursor/turkish-word-order-fa.mdc` to `.cursor/rules/` in your project.
See `cursor/README.md` for Windsurf, Cline and Continue equivalents.

### Standalone CLI

```bash
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py check "Ev güzel çok."
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py fix "Ev güzel çok."
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py quiz --seed 7 --reveal
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py anki cards.tsv
```

Python 3 stdlib only. `check` exits 1 on error, 0 when clean.

## Tests

```bash
python3 -m pytest tests -q
```

25 tests: every pair-bank sentence flags its rule, every correct sentence
is clean, `fix()` round-trips wrong → correct exactly, guards stay clean,
CLI exit codes.

## Roadmap

- More verb stems and aorist/necessitative (-malı) form recognition
- Time/place adverb ordering inside the clause (bugün okula vs okula bugün)
- Converb (-ip, -ince, -erek) clause order
- MCP server wrapper (deferred)

## License

MIT © 2026 Mohammad Abbasi
