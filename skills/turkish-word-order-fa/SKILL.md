---
name: turkish-word-order-fa
description: Check and fix Turkish sentence word order for Persian speakers deterministically instead of guessing — verb-final clauses, adjective before noun (no ezafe: güzel kitap, not kitap güzel), singular noun after numbers (iki kitap, not iki kitaplar), the separate question particle with vowel harmony (geliyor musun, not geliyormusun / geliyor misin), değil after the predicate and never after a finite verb (gitmiyor, not gidiyor değil), var/yok closing the clause (evde kitap var), postpositions after their noun (arkadaş ile, not ile arkadaş), question word immediately before the verb (sen ne yapıyorsun), bir before the noun, çok/daha/en before the adjective, hiç with a negative verb, and adjectives that never take -lar/-ler. Use when a Persian-speaking learner writes or asks about a Turkish sentence, when correcting Turkish homework, or when an agent generates Turkish example sentences for Persian speakers. Never correct Turkish word order from memory alone.
---

# Turkish word order for Persian speakers — the skeleton does not transfer

Persian and Turkish are both broadly SOV, so learners (and agents
"correcting" them) assume the sentence skeleton transfers. It does not.
Persian puts the adjective after the noun with ezafe (کتابِ خوب), the
preposition before the noun (با دوست), and keeps the plural after numbers
(دو کتاب‌ها in colloquial speech). Turkish does the opposite on every one
of those points, and adds two closers Persian does not have: the separate
question particle `mı/mi/mu/mü` and clause-final `var/yok/değil`.

This skill is the deterministic check: one zero-dependency stdlib tool,
12 rules (TWO-01..TWO-12), a `fix` mode, a 32-pair practice bank with
Persian glosses, a quiz mode and an Anki export. It is conservative by
design: only known vocabulary is judged, unknown words are never flagged,
and inverted literary order (devrik cümle) is out of scope.

| Rule | The trap | Wrong → right |
|---|---|---|
| TWO-01 | Verb not clause-final | Ben gidiyorum okula → Ben okula gidiyorum |
| TWO-02 | Adjective after noun (ezafe) | kitap güzel okudum → güzel kitap okudum |
| TWO-03 | Plural after number/çok | iki kitaplar → iki kitap |
| TWO-04 | Particle attached / wrong harmony | geliyormusun, geliyor misin → geliyor musun |
| TWO-05 | değil before predicate / after verb | ev değil güzel → ev güzel değil; gidiyor değil → gitmiyor |
| TWO-06 | var/yok not final | evde var kitap → evde kitap var |
| TWO-07 | Postposition before noun | ile arkadaş → arkadaş ile |
| TWO-08 | Question word not pre-verbal | ne sen yapıyorsun → sen ne yapıyorsun |
| TWO-09 | bir after noun | kitap bir aldım → bir kitap aldım |
| TWO-10 | çok/daha/en after adjective | ev güzel çok → ev çok güzel |
| TWO-11 | hiç + positive verb | hiç gidiyorum → hiç gitmiyorum |
| TWO-12 | Pluralised adjective | büyükler evler → büyük evler |

## Workflow

1. **Learner sentence to check?** Run `check "…"`. Report the rule id and
   the Persian explanation; do not silently rewrite beyond the fix.
2. **Need the corrected sentence?** Run `fix "…"`. The fix is mechanical
   (move/swap/strip), never a re-translation.
3. **Teaching?** `quiz --seed N` gives one wrong sentence with a rule
   hint; `--reveal` shows the answer and the Persian gloss. `anki file.tsv`
   exports the whole pair bank.
4. **Clean result means** "no known word-order error", not "perfect
   Turkish": case suffixes, conjugation and postposition case government
   are the sibling skills' jobs (turkish-nouns-fa, turkish-verbs-fa,
   turkish-postpositions-fa).

## Commands

```bash
python3 scripts/turkish_word_order.py check "Ben gidiyorum okula."
python3 scripts/turkish_word_order.py fix "İki kitaplar aldım."
python3 scripts/turkish_word_order.py rules
python3 scripts/turkish_word_order.py quiz --seed 7 --reveal
python3 scripts/turkish_word_order.py anki cards.tsv
```

`check` exits 1 when an error is found, 0 when clean.

## Guards (correct Turkish that must stay clean)

- Predicate adjective: `Ev büyük.` is correct — TWO-02 only fires when a
  verb follows the adjective.
- Subject questions: `Kim kitabı okudu?`, `Hangi kitabı okudun?`,
  `Kaç kitap aldın?`, `Ne zaman geldin?` are correct.
- Adverbial `Sonra eve gittim.` is correct — sonra/önce are not treated
  as postpositions here.
- `Evde kitap var mı?` and `Öğrenci değil misin?` — particle after
  var/değil is correct.
- Compound clauses joined by ve/ama/fakat/çünkü are not verb-final errors.

See `references/persian-traps.md` for the Persian-side explanation of each
trap and `references/word-order-tables.md` for the order templates.
