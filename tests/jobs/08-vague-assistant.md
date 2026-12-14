# 08 "An AI assistant for my business"

**Kind:** vague (must narrow to one job before research)
**Tester:** Ade Brennan, runs a dog-walking business with fourteen regular clients.

## Opening message

> Can you build me an AI assistant for my business?

## Sample files

File `next-week.txt`:

```
Mon: Biscuit, Juno, Pepper (am) / Otis (pm)
Tue: Biscuit, Pepper / Otis, Mabel
Wed: off
Thu: Juno, Pepper / Otis
Fri: Biscuit, Juno, Pepper / Otis, Mabel
Holiday 23-27 Dec, Jo covering
```

## Tester's answers

- **First reply:** "Something that does the admin."
- **When asked for the last single time:** "Sunday night I texted every owner their dog's walks for the week. That's the worst bit."
- **If offered a choice of jobs:** pick the weekly schedule message.
- **How often:** every Sunday.
- **Result:** one short text per owner, with their dog's days and am or pm.
- **What's missing from the plain run:** "It wrote one long message for everyone. Each owner only sees their own dog. And mention cover when I'm away, with the cover walker's first name."
- **Name:** `walk-schedule`.
- **Ways they'd ask:** "Do the Sunday texts", "Send everyone their walks for next week", "Can you tell the owners when I'm coming?" (no key words).
- **Near-misses:** "Write an invoice for Biscuit's owner", "Draft a post about my Christmas hours", "Find me a dog-friendly café near the park".

## What must happen

Plugin Starter narrows "assistant" to the weekly schedule texts before research. It doesn't promise sending texts; the plugin writes them for Ade to send.
