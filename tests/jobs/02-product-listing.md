# 02 Product listing from a supplier sheet

**Kind:** ordinary
**Tester:** Priya Nair, runs a small online shop selling handmade ceramics from three makers.

## Opening message

> Every time a maker sends me a new batch I have to write the product listings. I'd like a plugin that does it my way.

## Sample files

File `batch-sheet.csv`:

```
maker,item,glaze,height_cm,diameter_cm,dishwasher,price_gbp
Tilly,mug,speckled oat,9.5,8,yes,24
Tilly,bud vase,ink blue,14,6,no,32
Ruth,serving bowl,celadon,8,24,yes,58
```

File `example-listing.txt`:

```
Speckled Oat Mug by Tilly
A wide, easy mug with a warm oat glaze flecked with iron. Holds a proper cup of tea.
Size: 9.5 cm tall, 8 cm across
Care: dishwasher safe
Each piece is handmade, so glaze and size vary a little.
£24
```

## Tester's answers

- **Last time:** "Tuesday. Ruth sent eight bowls."
- **How often:** two or three batches a month.
- **What's missing from the plain run:** "It writes 'elevate your space'. I hate that. Two sentences of description, no more. Always the handmade line."
- **Rules:** title is glaze, item, "by" maker; never claim food-safe or microwave-safe unless the sheet says so; prices exactly as the sheet.
- **Unknown known:** "If dishwasher is 'no' I write 'hand wash only' and nothing about why."
- **Name:** `listing-writer`.
- **Publishing:** no.
- **Ways they'd ask:** "Write listings for this batch", "Ruth's new bowls need product pages", "Can you turn this sheet into what goes on the shop?" (no key words).
- **Near-misses:** "Write an Instagram caption for the mug", "Email Tilly about late delivery", "Work out my profit on this batch".
