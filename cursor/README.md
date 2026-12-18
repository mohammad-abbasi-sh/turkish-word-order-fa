# Using turkish-word-order-fa outside Claude

The same 12 rules, packaged for other agents:

## Cursor

Copy `turkish-word-order-fa.mdc` into `.cursor/rules/` in your project.
It activates on Markdown/text files; mention Turkish homework or example
sentences and Cursor will apply the rules (and can run the bundled CLI
for a deterministic check).

## Windsurf

Copy the body of `turkish-word-order-fa.mdc` (everything below the
frontmatter) into `.windsurf/rules/turkish-word-order-fa.md`.

## Cline

Copy the body into `.muserules/turkish-word-order-fa.md` in your project.

## Continue

Add the body as a rule file under `.continue/rules/turkish-word-order-fa.md`,
or reference it from your `config.yaml` `rules:` list.

## Any agent with shell access

The checker itself is agent-agnostic, stdlib-only Python:

```bash
python3 skills/turkish-word-order-fa/scripts/turkish_word_order.py check "Ben gidiyorum okula."
```

Exit code 1 = word-order error found (rule id + fix printed), 0 = clean.
