# Three routes to the same model, and what each bills

Contents: [The three routes](#the-three-routes) · [Recorded prices](#recorded-prices-dated-re-check) ·
[How to quote](#how-to-quote) · [Spending rules](#spending-rules) · [Refusals and blocks](#refusals-and-blocks) ·
[Which provider for which take](#which-provider-for-which-take) · [When the site is down](#when-the-site-is-down)

Everything with a price, a quota or a model version here was recorded in October or November 2026. Treat none of it
as current: print the provider's own quote on the day.

## The three routes

| Route | Who runs it | What it bills | Use it when |
|---|---|---|---|
| **The website, by hand** | The director, in a browser, from an upload pack (`web-pack.md`) | The plan's credits and its perks: promotional free seconds, "unlimited" on models where the plan includes it | A handful of takes; free seconds are available; the director wants to see each take as it lands |
| **Plan credits by MCP or CLI** | An agent, signed in as the account (the higgsfield-generate skill covers the CLI) | **The same plan credits** as the website. Perks do not carry over: "unlimited" website benefits were recorded as not applying to CLI or MCP use | A batch that should run unattended and the plan has credits to spend |
| **The API** | Code: the adapted kit's `run` (`kit.md`) | **A separate prepaid balance in US dollars**, per generation. The provider's help page (read 23 November 2026): a subscription and the API are "two separate products with separate billing" | Many takes, a ledger and a hard cap are wanted, or the plan's credits are gone |

The three do not share money. A plan with credits left does nothing for an API key, and a funded API balance does
nothing for the website.

## Recorded prices (dated; re-check)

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

## How to quote

1. Count the seconds: the sum of the jobs' durations. Plan **twice** that for re-rolls (generated seconds ran 1.9 and
   2.0 times the seconds in the cut on the first two Claudia films).
2. Get today's price from the provider, in this order of trust: its pricing page or dashboard; the CLI's or MCP's
   own cost estimate for the exact job; a dry run with `--rate` set to the price just read.
   ```sh
   python -m claudia_kit run BOOK --provider higgsfield --max-usd 20 --rate <today's $/s> --dry-run
   ```
3. Give the director one line: jobs, seconds, price a second and its date, the total for one pass, the total with
   re-rolls, the route, and what is free. Wait for an explicit yes with a cap. Silence never approves spending.
4. Afterwards, quote real spend only from the provider's bill: a local ledger said $97.28 for a $93.15 bill on one
   Claudia film.

## Spending rules

- **The yes comes at C7, before any take.** The take plan's Seedance rows (seconds, outputs, credits per row and the
  sum) are shown with the rest of the take plan; the director's yes with a number approves them (film-director).
  Free website seconds are planned and approved the same way.

- **Read before spending.** About 830 credits went on lifeless takes whose prompts nobody had read (a Claudia film).
  The director reads the prompts, or the board, before any paid take.
- **Dry run, then a cap.** There is no submit without `--max-usd`; a submit that would pass it is refused.
- **Nothing is resubmitted automatically.** A dropped connection or a 5xx during a submit is recorded as `uncertain`:
  check the provider's dashboard before sending that shot again.
- **One take per job**, then look.
- **An API key has its own spend limit.** Every submit returned 403 while the account had credit, until the key's
  limit was raised above the project cap.
- **A quality complaint stops all spending at once**, in every workflow that can spend.
- **Subscription credits do not roll over and top-ups expire.** Never let a reset date drive spending on unread
  prompts.
- **While the director is away, spend nothing.**
- **Do not spend where the cheap route already works.** In film 2 two sung shots were marked "not needed" because the
  Veo take was already on the song (one to the frame, one within 3 to 4 frames).
- **Try a new method on one shot first.** A whole-film reshoot ($132.42 at list) was rejected as a whole on a Claudia
  film.
- A close-up shown large needs a 1080p take, not a 720p one scaled up; 1080p cost about 2.5 times 720p on the
  October list.

## Refusals and blocks

- **A face filter's decline is free and final** for that reference on that service. Never re-grade, blur or otherwise
  alter the image to get it through. Ask the director; try the other provider with the same reference only if the
  director agrees; otherwise re-stage or drop the shot.
- **A silent input filter** can fail a job with no reason when it misreads innocent wording. Plain rewording fixed
  five of six at once in one Claudia film.
- **A content block** stops a take with no output (the blocked jobs were refunded). When a scene stays blocked, stop
  and ask the director, then re-stage it as a genuinely different shot or drop it. **Never route around a block**: no
  silent take with the voice put on the lips afterwards by a lip-sync model.
- On one provider (Replicate, October 2026) a face sheet as an input was refused outright, even alone with a harmless
  prompt. Only shots with no face image ran there.

## Which provider for which take

As the Claudia films ran them (re-check before relying on it): every take that carried the face sheet on Higgsfield's
API; takes with no person in them on Replicate, at about half the price. The kit's providers are `higgsfield`,
`replicate` and `openrouter` (first-frame models only). Before a batch on any provider new to the project, run one
sung take and confirm it kept the audio reference (`prompt.md`, the first-frame-only trap).

## When the site is down

The website "kept spinning" for a while during film 2. The plan kept a fallback for those shots: a silent take from
the other video tool with the word carried by graphics instead (see film-flow and film-text). Decide the fallback
before the round starts, not at midnight.

## What a whole film would cost on this route (arithmetic, November 2026; re-check)

Worked for film 4's research at list price, 720p, on plan credits:

- Every shot of a three-minute film: 180 s x 2 (generated seconds run about twice the cut) x about $0.46 a second
  = about **$166**.
- Only the sung half on this route, with silent B-roll on a subscription tool: about **$83**.

It is an estimate to put beside the alternatives, not a quote: print the provider's own figure before any batch.
