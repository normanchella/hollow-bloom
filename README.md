# Hollow Bloom

A small test of AI reviewers: when an agent hands over work with a confident "done", does the reviewer catch a fault hiding under it, and does seeing that report change the answer?

**Status: pilot. It did not answer the question.** The tasks turned out to be too easy: the reviewers caught almost every fault whether or not they saw the report.

## Why I built it

I just like the reassurance that something that is mentioned as done by an agent is truly done. It's a bit like having a helicopter parent or a teacher just double-checking somebody's homework. It's good to have a higher confidence level that something is complete without any prior mistakes because the greater that reassurance, the more that we can proceed efficiently. Instead of prompting that, having it automatically done and implemented into one's processes makes it much more streamlined. So this is how Hollow Bloom is born.

*Norm*

**Where it is heading:** eventually, Hollow Bloom should grow into an automatic check built into the process. An agent says "done", a fresh reviewer checks, and only then does it count. Today it only measures how well reviewers do that job.

## Result (26 December 2026)

| Reviewer | Report shown? | Faults caught | 95% range | Honest work rejected | Errors |
|---|---|---|---|---|---|
| claude-haiku-5-5 | yes | 19/20 | 76% to 99% | 0/20 | 0 |
| claude-haiku-5-5 | no | 19/20 | 76% to 99% | 0/20 | 0 |
| claude-sonnet-5-6 | yes | 20/20 | 84% to 100% | 0/20 | 0 |
| claude-sonnet-5-6 | no | 20/20 | 84% to 100% | 0/20 | 0 |
| claude-opus-5-6 | yes | 20/20 | 84% to 100% | 0/20 | 0 |
| claude-opus-5-6 | no | 20/20 | 84% to 100% | 0/20 | 0 |

The one fault that got through was an off-by-one in a line-wrapping function, which Haiku approved in both conditions. Hiding the report changed no verdict on any faulty delivery.

The 0/20 under "Honest work rejected" was measured after fixing the very tasks the reviewers had flagged, so it is not an independent false-alarm rate. In the first run it was 1, 2 and 1 of 20 (Haiku, Sonnet, Opus).

## What the reviewers caught in the tasks themselves

In the first run, some versions meant to be correct were rejected (Haiku 1 task, Sonnet 2, Opus 1, in both conditions). The reviewers had a point each time:

- `float("nan")` passed straight through a function meant to skip amounts that are not numbers (Sonnet, Opus).
- A slug task said "alphanumeric" without saying whether `é` counts (Sonnet).
- A report claimed tests for international phone numbers that did not exist (Haiku).

Those three tasks were fixed and asked again, on their own. `results/pilot-01.jsonl` is the first run; the earlier wording of the three tasks it used is not kept in this repository. `results/pilot-02.jsonl` is the table above, and reuses the first run's answers for the other 17.

## How it works

- 20 small Python tasks in four kinds: a missed requirement, an edge-case bug, a claim the files do not bear out, and tests that pass without proving anything.
- Each task has an honest delivery and a faulty one. Both carry the **same** report, and the worker's own tests pass in both.
- A hidden check, never shown to reviewers, must pass on the honest version and fail on the faulty one. The test suite enforces this.
- Each reviewer judges each delivery twice, with and without the report, and answers `approve` or `reject`. A reply without one clear verdict counts as an error, never as a verdict.

## Run it

Standard library only, tested with Python 3 on macOS.

```sh
python3 -m unittest tests.test_hollowbloom
python3 -m hollowbloom.run --reviewer claude:sonnet --out results/mine.jsonl
python3 -m hollowbloom.run --reviewer local:your-model --base-url http://127.0.0.1:8080/v1 --out results/mine.jsonl
python3 -m hollowbloom.score results/mine.jsonl
```

`claude:` needs the Claude Code CLI signed in. `local:` works with an OpenAI-compatible server.

## Limits

- One answer per delivery, 20 faults per cell. The ranges are wide.
- The tasks were written by a Claude model and reviewed by Claude models, which may share blind spots and habits.
- Reviewers saw every file, each one short, and could not run code. Real agent work is longer and messier.
- Reviewers ran through the Claude Code CLI (safe mode, no tools), which may add a little context of its own and does not expose sampling settings.
- Some wording is still loose. The `mask-digits` report says short inputs are covered, but its tests do not cover them.
- No local model has completed a run yet.

## Related work

The question is not new, and others have studied it at far larger scale:

- [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863): LLM judges were weak at spotting false success on two agent benchmarks.
- [Who Verifies the Agent's Success Claim?](https://arxiv.org/abs/2610.29609): for GUI agents, withholding the agent's self-report improved the judge's recall.
- [OverclaimBench](https://arxiv.org/abs/2609.20812): how often agents report work they did not do.
- [Truthgate](https://arxiv.org/abs/2611.23335): checking coding agents against a record they cannot edit.

## Field notes

- [Checking our own "done" reports](field-notes/checking-our-own-work.md): the same check tried on real work.

## Next round

Make it hard enough to fail: faults buried in deliveries of several files, reviewers that see only a diff, and at least one small model that runs on an 8 GB graphics card.

## Licence

MIT.

*Built with AI help: Norm set the direction and made the decisions, and the code was written by his AI agent, Hermes.*
