# Spending: how money is quoted, approved and reported

Every price, quota and model version here is dated (October or November 2026) and comes from the films' records
and the Claudia notes. Treat none of them as current: print the provider's own quote before every batch.

**Nothing is spent without the director's yes.** The yes comes before the spend, never at the review of what was
made: a checkpoint that shows results (C2 the song, C5 the sheets, C6 the first frames) cannot approve the money
that made them.

## Where each yes is asked

| What | When the yes is asked | What the yes must name | Billing |
|---|---|---|---|
| Suno generations | right after C1, before any generation | the number of generations; credits, or "on the subscription" | not recorded whether Suno bills per generation through MCP; ask, and do not invent tool names |
| Codex sheet round 1 | at C4 | the scope: which round, how many items | the director's subscription; no dollar figure |
| Codex fix rounds and first frames | at C5 (and per later round) | the scope: which shots or sheets | the director's subscription; no dollar figure |
| Video takes per supplier (Flow, Seedance, others) | C7 | outputs, generated seconds and credits per supplier, from the take plan | plan credits per supplier |
| Topaz upscale | C10 | the free estimate's credits and the cap given to the runner (`MAX_CREDITS`) | the API balance |
| Voice, sound or any other credit-billed tool | per item, when proposed | a credit figure per item | per tool |

**Codex still and sheet rounds run on the director's subscription.** The task says "runs on the director's
subscription, no cost limit" and carries no dollar estimate, cap or "stop at $N" line: the director's standing
rule since 29 November 2026 (film 7: "on the subscription: no cost limit"). What he approves for those rounds is
the scope. The per-still price in the table below stays only as a dated note for other image routes.

## The rules

1. **Estimate from the take plan before every batch.** The plan (`film-motion`) gives each shot's supplier,
   approach, outputs, seconds per output and planned retries; sum them per supplier and multiply by that
   supplier's dated rate. Where no plan exists yet, use planned seconds x list price x 2: generated seconds ran 1.9
   and 2.0 times the seconds that ended in the cut on the first two Claudia films. Quote the figure with its
   arithmetic and wait for an explicit yes.
2. **Silence never approves spending.**
3. **Quote real spend only from the provider.** Local ledgers drift (one said $97.28 for a $93.15 bill) and count
   free declines. The ledger is for planning and for the cap; the bill is the truth.
4. **A quality complaint stops all spending at once**, in every workflow that can spend, not only the one named.
   (About 830 credits once went on prompts nobody had read, and a background workflow kept spending after the
   director had flagged them.)
5. **Put the cap in the job runner**, not in a promise: the runner refuses any submission that would pass the cap
   at list price.
6. **Ask for a target and a cap per supplier** in the first conversation, and which suppliers the director has.
7. **One take per job; re-roll only failures; get the inputs right first.** A second take made "for a choice" is
   paid for whether it is used or not.
8. **Try a new method on one shot before the film**, several ways, side by side. (A whole-film reshoot with a new
   model, $132.42 at list, was rejected as a whole.)
9. **Fixes, then reshoots, then re-lights.** A re-light or outfit change made before a shot is final is paid twice
   ($148.10 of $357.51 on one film went to takes the final does not show).
10. **Never let a deadline drive spending on unread prompts**: not expiring credits, not a plan reset.
11. **Declines by a filter are free and final on that service.** Never alter an image to get it past one.
12. **Free comes first**: fix in the edit, move a still in code, re-use a spare take, before paying for a new one
    (film 2 fixed 24 shots in the edit with no new footage).
13. **Record each paid job's id beside its inputs** so a restart adopts the queued job instead of paying again.
14. **Generated sound (voices, laughs, crowd) is approved per item, with a credit figure per item**, and the
    candidates go on a page of players for the director to pick; nothing goes into the mix until he picks. A
    generator that never requests a file it already has makes a re-run free. Where the service's key lives in
    another project, it is read there at call time, never copied, printed or put in a checkpoint (film 4, after the
    director's "use the same as in the five percent, that's the same API").

## The quote, as a message

> Take plan, <date>. Flow (Omni 1.2, 720p): N1 outputs, S1 generated seconds, about C1 credits first pass (S1 x R1
> credits per second); with the planned retries N1' outputs, S1' s, C1' credits. Seedance: N2 takes, S2 s, about
> $X2 (S2 x $P2 per second). Total ceiling: <sum per supplier>. Cap in the runner where there is one. Go?

Give the arithmetic, the date of each rate and where it was read. If the director answers anything but a clear
yes, nothing is submitted. Film 7's Flow book is the worked example: 69 outputs, 304 generated seconds, 912
credits first pass; 91 outputs, 402 seconds, 1,206 credits with every planned retry (Omni Flash 1.2, 720p, 3
credits per generated second, November 2026, re-check). Film 6 planned 600 credits for its 30 band outputs and
900 with the B-roll, before any take.

## Three billing routes for the same model

Worked example: Higgsfield in November 2026, where film 2's sung takes ran. Other providers differ; the point is
that "I have a plan" does not mean an agent can spend it, and an API bill is separate from both.

| Route | Who runs it | What it bills | Good for | Watch for |
|---|---|---|---|---|
| **Website** | a person in a browser | the plan's credits, plus plan perks (models included as "unlimited", promotional free seconds) | a handful of takes run by hand from prepared upload packs (the `film-seedance` and `film-books` skills) | free seconds are a real budget line: film 2 ran four 4-second sung takes by hand, 16 of about 21 remaining free seconds, and a re-run with a wider audio window would have been a paid job |
| **MCP or CLI**, signed in as the account | an agent or a script | the same plan credits as the website; no API key | batches inside a plan | "unlimited" perks do not automatically carry over; credits do not roll over and top-ups expire |
| **API**, pay as you go | code (for example the Claudia kit's `run`) | a separate prepaid balance in US dollars, per generation; the plan is not involved | long runs with a cap in the runner | a key has its own spend limit: every submit returned 403 while the account had credit, until the key's limit was raised above the project cap |

For the installed tools on these routes, see the installed `higgsfield-generate` skill; for the kit's runner, its
dry run and its `--max-usd` cap, see `film-seedance`.

## Recorded list prices (dated; re-check)

| What | Price | Recorded |
|---|---|---|
| Seedance 2.5, Higgsfield pay-as-you-go API, 720p | $0.2647 per second | November 2026, film 2's handoff |
| Seedance 2.5, Higgsfield API, 720p | $0.4622 per second (a 4 s take $1.85) | October 2026, the Claudia notes |
| Seedance 2.5, Higgsfield API, 1080p | $1.1372 per second (a 4 s take $4.55) | October 2026, the Claudia notes |
| Seedance 2.5, Replicate, 720p | $0.2312 per second; $0.9676 with a video input | October 2026, the Claudia notes |
| Seedance 2.5, OpenRouter, 720p | about $0.23 per second | September to October 2026, the Claudia notes |
| A video edit, or a take with a video input | bills the input seconds as well as the output | the Claudia notes |
| GPT Image 2.6 still, high quality | about $0.13 a still | the Claudia kit's README |

The two Higgsfield 720p figures differ between October and November. Both are given as recorded; neither is a
quote. Google Flow bills plan credits per generated second by model tier (see `film-flow`).

## Upscale credits (Topaz, dated; re-check)

The estimate, status and balance calls are free; a run spends credits, and a second submission is a second
charge, so the job id is kept and a rerun resumes the same job. Recorded spends: film 1, 41 credits to 1920x1080
(plus 3 for a test); film 3, 32; film 2, 27 (plus 2 for 93 re-cut frames sent again); film 4, 132 credits to
3840x2160 (November 2026). Code-made picture is rendered natively at 4K and bills nothing (film 5). For a mixed
film, only the generated picture is upscaled (untested, Nov 2026). The method and the checks: `film-finish`.

## Suno (not recorded)

Whether Suno generations through MCP bill credits, and what a round costs, is not recorded in any project. Ask
the director before the first generation and record his answer per film.

Video spend across the Claudia films, measured, by scale: $3 to 20 for a quick film on stills and a few cheap
takes; $50 to 110 for a film of sung takes; $90 to 590 for the full films.

## Ledger versus bill

- The ledger (`09-takes/<supplier>/ledger.jsonl` beside that supplier's `requests.json`; the upscale's job record
  in `13-final/master/`; one line per paid call: date, service, route, job id, shot, seconds, list price,
  status) exists so the cap can be enforced and so a crash does not lose job ids.
- The bill is read from the provider's usage page by the director or by a signed-in tool. Report spend to the
  director only from there, and say the date and the page.
- When they disagree, the bill wins and the ledger gets a correcting line, never an edit.
