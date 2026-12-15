# What a good skill looks like

Read this before writing a skill. It describes what makes a skill work and ends with a complete worked example.

## What makes a skill work

1. **It owns one job.** One kind of starting point, one kind of finished result. "Turns a client's rough notes into a one-page proposal" is one job. "Helps with sales" is a dozen.

2. **Its name and description get it started at the right moments.** The AI sees only the name and description until it decides to open the skill, and in Codex it may see only the name. So the name says the place and form of the result (`instagram-caption`, not `bake-caption`), and the description has to say, in this order:
   - **When to use it**, in the words the person actually types.
   - **When not to**, naming the near-misses from the grill.
   - **What it does**, in one short sentence.
   Keep it under about 500 characters. Lead with the most common way they ask.
   When a near-miss is about the same things for a different place or form (this week's bakes for the shop board, not for Instagram), open with the place and form the job is for, and name that near-miss in the person's words under when not to. An AI weighing a close request reads the first few words hardest. Names and descriptions compete with every other installed skill for limited room, and long descriptions get cut.

3. **It is lean, and opens detail only when needed.** The main file holds what every run needs: the steps, the checks and the rules. Anything only some runs need, such as a long checklist, a style guide or a special case, goes in a reference file. The main file says exactly when to open it ("For a proposal over $10,000, read references/large-deals.md"). Main file under about 150 lines.

4. **Every step has a "Done when" line.** It says what someone could look at to see that the step is finished. "Draft the proposal" is a step. "Done when: the draft fills every heading in the template and quotes the budget the client gave" can be checked.

5. **It carries the person's knowledge, not generic advice.** The AI already knows the generic version. A skill is worth having for what it adds:
   - the checks they make first,
   - the mistakes new people make,
   - the things they never do,
   - how they tell a good result from a bad one at a glance.
   If a line would be true of anyone's version of the job, cut it.

6. **It learns from real examples.** One or two cleaned past results show the AI the target better than a paragraph describing it. Say what makes each example good.

7. **It says what to do when something's missing.** Ask, skip, or stop: the grill decided which. A skill that guesses silently produces confident wrong work.

8. **It names what it never does without asking.** Sending, paying, deleting, publishing: anything that leaves the person's hands waits for their yes.

9. **It works anywhere.** No app names, no reliance on other plugins, no paths to someone's own computer. Where a step truly differs between apps, a short labelled note covers it.

10. **Code does the exact work, the AI does the judgment.** A calculation, a count or a file conversion that must be the same every time goes in a script, when the plan has one. Deciding what a client really needs stays with the AI and the person.

## Common faults to catch

| Fault | Fix |
|---|---|
| Description says only what it does | Add when to use it and when not to, in the person's words |
| A near-miss on the same subject keeps starting it | Name the skill for the place and form of its result (`instagram-caption`, not `bake-caption`; the plugin keeps its own name), lead the description with them, and name that near-miss word for word under when not to |
| Description over 500 characters | Cut adjectives and repeated words; keep the triggers |
| Steps like "be thorough" or "use best practice" | Replace with the person's actual check from the grill |
| Main file over 150 lines | Move branch-only detail into a reference file with a clear "read when" |
| Invented facts, prices or rules | Remove, or source them from the research and the person's yes |
| A rate, price or legal limit that changes over time | Write it with its source and the date it was read, and a line telling the AI to say it may be out of date and to check |
| A file in the skill that no step points to | Link it from the step that needs it, or remove it |
| A step with no "Done when" | Add what someone would look at to know it's done |
| Example with real names or numbers | Replace with placeholders, and show the person before saving |
| "Ask the user for anything missing" | Name what's needed and what to do without it |

## Worked example

This example is made up, for a freelance designer who turns client call notes into proposals. Use it for its shape, not its content.

```markdown
---
name: proposal-writer
description: Use when I have notes from a client call and need a proposal, quote or scope to send them, or say "write this up for the client". Not for invoices, contracts or follow-up emails. Turns call notes into a one-page proposal in my format, with budget, scope, timeline and what's not included.
---

# Proposal writer

Turn notes from a client call into a one-page proposal in my format.

## Before you start

Check the notes for these three things. If any is missing, ask me for it and wait; don't guess:
- the client's budget, or a range
- the deadline they need
- who signs off on their side

## Steps

1. **Pull out the facts.** List what the client asked for, their budget, their deadline and their sign-off person, using only the notes.
   Done when: every fact on the list points to a line in the notes.
2. **Choose the package.** Match the ask to Starter, Standard or Full in references/packages.md. If it falls between two, pick the smaller one and say why in one line.
   Done when: one package is chosen, with its reason.
3. **Write the proposal.** Follow the shape of examples/bakery-rebrand.md: the client's goal in their words, what I'll deliver, timeline, price, and "Not included".
   Done when: every heading is filled and the price matches the package.
4. **Check it before showing me.**
   - The price is within their budget, or the gap is explained in one line.
   - "Not included" lists at least printing, photography and extra revision rounds.
   - Nothing promises a date earlier than two weeks from today.
   Done when: all three checks pass.

## Never

- Never send it to the client. Show it to me.
- Never offer a discount. If the budget is short, offer a smaller package instead.

## Examples

- examples/bakery-rebrand.md: a Standard package. A good proposal because the goal is in the client's own words and "Not included" heads off the usual arguments.
```

What makes it good:
- The description opens with how the designer actually asks, and names three near-misses.
- The "before you start" checks are the designer's own unknown-knowns from the grill.
- Each step has a "Done when" that someone could check.
- Package detail lives in a reference file and is opened only at step 2.
- The "Never" rules came straight from the grill.
- It runs in either app without change.
