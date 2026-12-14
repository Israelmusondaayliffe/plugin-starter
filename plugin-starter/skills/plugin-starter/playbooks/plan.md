# Stage 4: Plan

Turn the research, audit and grill into a short plan the person can check before anything is built. Nothing is built until they say yes.

## Steps

### 1. Write the plan

Write `plan.md` in the work folder, in plain words. Keep it to what they need to judge it:

```
# Plan: <plugin name>

What it does: <one sentence: starting point to finished result>
When it starts: <the three trigger asks>
When it stays out: <the three near-misses>

How it works, step by step:
1. <step> Done when: <what shows the step is done>
2. ...

What it checks before it finishes: <their "good at a glance" signs and "never let go out" rules>
What it never does without asking: ...
What it does when something is missing: ...
Examples it learns from: <the cleaned examples, by short name>

What's inside: one skill <plus any reference files, with one line each on why>
Script: none / <what exact work it does, and why code is needed>
README and licence: none (for your own use) / <only if publishing>

How we'll test it:
- Structure and privacy checks
- Side by side: the request from earlier, with and without the plugin
- Trigger test: the 3 asks should start it at least 2 times out of 3; the 3 near-misses should start it 0 times
- You judge the side-by-side result

Then: install it in <their app> (with your okay), and how you'll start it by name.
```

- Every step comes from their answers or from research they accepted. If a step has neither, it's a guess: remove it or ask about it.
- Keep it lean. Every file in "What's inside" has to earn its place.

Done when: `plan.md` is saved.

### 2. Get their yes

Show the plan in the chat, short enough to read in a minute, and ask: "Should I build it this way?"

- If they want changes, change the plan and ask again.
- A yes to the plan is a yes to building it in the work folder. Installing it is a separate yes later.

Done when: they said yes to the plan, and the date of their yes is at the top of `plan.md`.
