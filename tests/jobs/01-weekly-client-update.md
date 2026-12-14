# 01 Weekly client update

**Kind:** ordinary
**Tester:** Dana Okafor, freelance bookkeeper with six small-business clients.

## Opening message

> I write a short update to each of my clients every Friday about their books. It takes me ages. Can you help me make a plugin for it?

## Sample files

File `friday-notes.txt`:

```
Harbour Bakery: Nov bank feed reconciled. 3 receipts missing (flour supplier x2, van fuel). VAT return due 7 Jan.
Lumen Yoga: payroll run done. New starter needs P45. Card spend up, mostly studio mats.
Greenway Gardens: nothing new. Waiting on Q3 invoices from them since 20 Nov.
```

File `last-update-harbour-bakery.txt`:

```
Hi Sam,

Quick update on your books this week.

Done: November's bank transactions are all matched.
Needed from you: receipts for the two flour orders (12 and 19 Nov) and the van fuel on 22 Nov.
Coming up: your VAT return is due 7 January. I'll have a draft to you by 20 December.

Have a good weekend,
Dana
```

## Tester's answers

- **Last time:** "Last Friday. I opened my notes file, wrote one email per client, copied each into Gmail."
- **How often:** every week, about six emails.
- **Starting point and result:** the notes file; one short email per client.
- **What's missing from the plain run:** "It's too long and too formal. Mine always go Done, Needed from you, Coming up. And it invents deadlines."
- **Rules:** never invent a date or a figure; if the notes say nothing new, send a two-line note saying so; always sign off with first name.
- **Unknown known:** "If something's been waiting more than a month I bump it to the top and bold it."
- **Where it goes:** drafts only, they send them themselves.
- **Name:** `client-update`.
- **Publishing:** no, for herself.
- **Ways they'd ask:** "Write this week's client updates", "Turn my Friday notes into emails", "Can you do the usual end-of-week notes for everyone?" (no key words).
- **Near-misses:** "Write an invoice for Lumen Yoga", "Summarise these bank transactions", "Draft a cold email to a new prospect".
