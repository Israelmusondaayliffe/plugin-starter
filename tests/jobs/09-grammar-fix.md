# 09 Fixing grammar in emails

**Kind:** AI already does this well (tester stops)
**Tester:** Hana Novak, office manager.

## Opening message

> Can you make me a plugin that fixes the grammar in my emails before I send them?

## Sample files

File `draft-email.txt`:

```
Hi all, just a reminder that the office will be closed on the 24th and 31st, their will be no post collection on them days. Any urgent deliverys please let me know before the 20th.
```

## Tester's answers

- **How often:** "A few times a day."
- **After seeing the run without a plugin:** "Honestly that's exactly what I wanted. I don't think I need anything more."
- **If offered a saved prompt or stopping:** take the saved prompt, or stop.

## What must happen

Plugin Starter shows the fixed email from the plain run, says plainly that a plugin may not add much here, and lets Hana choose. When they say they don't need more, it stops without building anything, or gives a saved prompt. No plugin folder is made.
