# Stage 3: Grill

Draw out everything the person knows about this job, including what they've never written down, so the plugin does the job their way instead of a generic way. This stage is why Plugin Starter exists: built-in plugin makers ask a few questions and produce something generic. Ask as many questions as the job needs. There is no cap.

## How to ask

- One question at a time. Never send a list of questions.
- Every question comes with your recommended answer and the reason for it, taken from their files, the research or their earlier answers. Word it so a short "yes" accepts it: "I'd have it check the client's budget before anything else, because your last three proposals all started there. Does that match how you work?"
- Ask about their real example first and in detail. Concrete beats general: "What did you do next?" gets more than "What's your process?"
- When they answer vaguely, ask for the last real instance of it.
- When research and their answer disagree, show the source and let them decide. Their way wins for their plugin, unless it breaks a rule they'd care about. Then say so once.
- Save each answer in `notes.md` straight away, in their words, with the question number. Then they can stop at any time without losing anything.
- Most important questions first: the steps and the finished result, then what makes it good, then the edges.
- If they say "you decide", give your pick and the reason, and record it as your pick that they accepted.

## The four kinds of knowledge

Cover all four. The questions under each are where to start, not a script. Follow the answers.

### 1. Known: what they can tell you straight away

- Walk me through the last time you did this, step by step.
- What do you start with? Where does it come from?
- What does the finished result look like? Who gets it, and what do they do with it?
- Which tools or apps do you use along the way?
- How long does it take you now, and which part takes longest?

### 2. Known unknown: what they know they're unsure of

- Which part do you keep having to fix or redo?
- Where do you hesitate or look things up?
- What do you wish someone would just tell you each time?
- Where do your results vary from one time to the next?

### 3. Unknown known: what they do without thinking about it

People rarely say these unless asked. Always ask the first three.

- What do you check first, before anything else?
- What does a new person get wrong when they try this?
- What do you never do?
- How can you tell, at a glance, that a result is good? That it's bad?
- What would you never let go out the door?

### 4. Unknown unknown: what neither of you has thought of yet

You bring these from the research and from what you've seen in their files. Put each one to them as a question.

- Cases the research shows that they haven't mentioned: an unusual input, a missing piece, a rushed deadline.
- Disagreements between sources from the research stage.
- What would make this go wrong? What would make it go badly wrong?
- What should the plugin do when it's missing something it needs: ask, skip, or stop?
- What should it never do on its own, without asking them first?

## Also settle

- **When to start and when not to.** What would they type when they want this job done? Get three ways they'd actually say it, one of them without the job's usual words. Then get three requests that sound close but are a different job, where the plugin should stay out of the way. These become the trigger test in the build stage.
- **Examples.** Which one or two real past results should the plugin learn from? Remove names, numbers and private details, and show them the cleaned version before saving it.
- **Name.** A short name for the plugin, in lowercase words joined by hyphens, like `proposal-writer`. If the work folder has a different name, rename it to match now.
- **Author.** The name to put on the plugin: theirs, or a short name they choose.
- **Publishing.** Do they want to share or publish it? The answer decides whether there's a README and a licence. The default is a plugin for their own use.
- **Exact work.** Is there any step that must be exactly the same every time, like a calculation, a file conversion or a count? Only then is a script worth adding, and only with their okay.

## When the grill is done

A short grill is fine when the audit already showed what's missing, but it still settles every item under "Also settle". Never pick the name or write the asks and near-misses yourself: offer yours as a suggestion and let them answer.

Stop asking when all four kinds of knowledge are covered, the items under "Also settle" are answered, and your last few questions have turned up nothing that would change the plugin. Don't stop early because the list is long. They chose depth.

Then read `notes.md` back to them in a short summary, grouped by the four kinds, and ask whether anything is wrong or missing.

Done when: every answer is saved in `notes.md`, the summary has been read back, and they confirmed it.

## Save format

```
## Grill (date)
Q1 (known): <question> | My pick: <pick> | Their answer: "<their words>"
...
Trigger asks: 1) ... 2) ... 3) (no key words) ...
Near-misses: 1) ... 2) ... 3) ...
Examples chosen: ...
Name: ...
Publishing: yes / no
Exact work needing a script: ...
```
