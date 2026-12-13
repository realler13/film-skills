# Routes and costs

## Before each job

Use `film-seedance` section 2 for resolution and individual approval. Follow
`film-director/references/spending.md` for any active studio hold (the latest dated spending decision) and the quote. Stop if the director is away, complains about quality or
has not approved the exact job.

1. Inspect the selected route, model, training terms and live quote (trust, in order: the provider's pricing page
   or dashboard, the tool's own estimate for the exact job, a dry run with `--rate` set to the price just read). Record date, source,
   currency, seconds, outputs and any input charges. Show first pass and retry ceiling separately.
   Early planning used twice the edit length because two films generated 1.9x and 2.0x.
2. Inspect **both** paid and cashback balances immediately before and after each cashback job.
   Compare available cashback to the full quote before submitting. A future rebate cannot fund
   the job. Stop on insufficient funds, an unreadable balance, an unexpected paid debit or an
   unexplained change. Record both readings. Seven isolated jobs on film 8 used this procedure.
3. Check the result before another request. Try an unfamiliar method once. A reshoot estimated
   at $132.42 at list price was rejected in full. Quote actual spend from the provider record.
   One ledger estimated $97.28 against a $93.15 bill.

## Provider documentation, checked 12 Dec 2026

- Replicate lists `bytedance/seedance-2.5` with native sound and 4 to 30 seconds for a
  fixed duration. It accepts up to 30 image, 10 video and 10 audio references and uses
  tags such as `[Image1]` and `[Audio1]`. Those limits apply to this provider. Keep the
  kit's shorter tested range (`windows.md`). A supported input still needs a studio trial.
- Higgsfield documents a one-hour signed upload URL. Send the returned upload headers,
  then use the **public** input URL. Poll the request id and save the result before
  `expires_at`. These general API instructions do not confirm a particular model or price.

## Routes observed in October and November 2026

Historical, unverified for a new job. Confirm the exact route's terms and availability.

| Route | Observation | What to check |
|---|---|---|
| Website, director-run (`web-pack.md`) | Plan credits, sometimes promotional seconds | Check the actual allowance before building the pack. |
| Video via CLI or connector | Shared the website credit pool. Website “unlimited” perks did not transfer. | Check the account and quote again. Never queue unattended jobs. |
| USD API (`kit.md`) | Separate prepaid balance per the provider help page read 23 November 2026 | Account credit did not prevent 403s when a credential had its own lower limit. Stop and report it. |

The October list put 1080p at about 2.5 times 720p. Earlier notes also warned about resets
and expiring top-ups. Neither a deadline nor a large close-up changes the studio rules.

## Recorded prices (unverified today)

| What | Price | Recorded |
|---|---|---|
| Seedance 2.5, Higgsfield's API, 720p | **$0.2647** a second | November 2026, film 2's handoff notes |
| Seedance 2.5, Higgsfield's API, 720p | **$0.4622** a second (a 4 s take $1.85) | October 2026, the Claudia kit's built-in list |
| Seedance 2.5, Higgsfield's API, 1080p and 480p | $1.1372 and $0.2056 a second | October 2026, the same list |
| Seedance 2.5, Replicate, 720p and 480p | $0.2312 and $0.1028 a second | October 2026, the same list |
| Seedance 2.5, Replicate, 720p with a video input | $0.9676 a second | October 2026, Claudia films |
| A take with a video input, or a video edit | Bills the input seconds as well as the output | October 2026, Claudia films |
| Seedance 2.5 by CLI, plan credits, 4 s at 720p | 28 credits (7 a second) | November 2026, a quote in film 2 |
| Free seconds on the website | The page budgeted 60 bonus seconds; a later note says 16 of about 21 remaining were planned | November 2026, film 2; the allowance's terms were not recorded |

**The two 720p API prices differ, a month apart, for the same model and provider.** Neither is known to be current.
The kit's `--dry-run` prints its October list unless you pass `--rate`.

What film 2 actually spent on sung takes: nothing but the director's time. Ten jobs of 4 to 6 s were built; the
takes were run on the website from packs, on free seconds. Its estimate for the API route was about $1.85 to $2.80 a take,
about $16 for one take each of eight jobs, $30 to $35 with retries.

For comparison, November 2026 arithmetic at the October API rate of about $0.46/s put
180 s x 2 at about $166, or $83 for the sung half. Those were USD estimates.

## Refusals and blocks

- A refusal ends that attempt. Confirm charges in the account. Earlier notes reported free
  declines or refunds, never a guarantee. In October 2026 Replicate rejected a face sheet even
  on its own. Stop and ask the director to restage or drop the shot. Never modify a reference,
  switch providers or add a mouth pass to bypass a block.
- Five of six unexplained failures once traced to ambiguous wording. Inspect ordinary input
  errors and describe the actual action plainly. Treat a possible policy block as a stop.
- For a service outage, agree a fallback in advance. Film 2 planned a silent shot with the
  word in graphics when the site stopped responding. A change of route needs its own approval.

## Historical alternatives

In November 2026 a talking portrait (HeyGen) was estimated at roughly a quarter of the price
per second. Singing was unproven and the director rejected the avatars because their motion
did not fit the scene. A first-frame Grok Imagine job could not take the vocal. Such a shot
depends on one still for identity and may add speech. Use the board decision in `film-seedance`
section 1. These comparisons remain unverified for current models.
