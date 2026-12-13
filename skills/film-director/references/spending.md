# Spending

Get the director's explicit approval before spending. Record the supplier, job, scope, numbers, date and
answer in `DECISIONS.md` and set the relevant `project.json` budget approval. A decline or an unclear answer
means stop. Prepare the work up to that point and wait. Changing routes does not change the answer.

**Studio holds.** A studio can pause paid spending for a while (it did in December 2026: plan allowances
and cashback only). Read the latest dated spending decision before any job. The end of a hold authorises no job.

## Where each yes is asked

| Work | When | What to confirm |
|---|---|---|
| Song | C1 and before each further round or download | Supplier, takes and credits, then the selected file and its download charge. Check the actual account before quoting |
| Sheets and fixes | C4 and each new round | Scope, image count, retry allowance and available quota. Count the whole film first. A test of 32 images hid a plan for hundreds |
| First or last frames | C5 and later changes | Shot IDs, approved cameras and image counts. Use the image route in `film-director` section 4 |
| Video | C7 and changed plans | Outputs, generated seconds, first pass and ceiling per supplier. See `film-motion/references/take-plan.md`, “Budget” |
| Topaz | C10 | Provider estimate and explicit `MAX_CREDITS` cap before the job. Use `film-finish` section 3 |
| Voice, effects or other billed work | Per item | Job and credit figure. Present playable candidates before mixing. Reuse the picked file on reruns |

**Higgsfield is video only, checked 12 Dec 2026.** The director must request and approve each job,
its model, length and cost. One approval covers one job, including on cashback. A batch cap cannot authorise
individual submissions. For Seedance plan 720p by default, 1080p only on cashback. Check both balances
before and after, and stop if paid credits move unexpectedly. A plan perk may be unavailable on another route.

**RunPod (LTX-2.5 lip-sync close-ups, 13 Dec 2026)** bills by the GPU hour while a pod runs, idle or not. The yes
names the GPU, its hourly price read that day, the shots and a hard stop (`pod.hardStopMinutes`). Stop the pod when
the batch ends and check the balance after. Seedance runs only when the credits allow.

## Quote before the run

1. Ask for a target and cap per supplier and how it treats uploads, including training. Resolve unknown
   terms with the director before sending material. Never expose credentials (`film-workflows` section 10). Read a key from its file at call time, never copied,
   printed or put in a checkpoint. A key pasted into a chat, prompt or log is burned: replace it.
2. Check the day's picker or provider quote. Record date, source, billing unit and any input or tier charges.
   Count every output, including multiples per click. Calculate each row at its length, then add approved
   retries separately. Keep currencies apart. Before a plan exists, twice the cut seconds at list price
   is a rough forecast only. Two films needed 1.9 and 2 times their used seconds.
3. Lead with the ceiling and the decision. For example, “Approve up to C credits on this supplier?
   N outputs of S seconds at R per second cost N × S × R. The ceiling includes K additional outputs.”
   Show the prompts first. Unread prompts once used about 830 credits and a background job kept spending
   after a complaint. Check for a stop before every submission, including retries and expiring credits.
4. Put the cap in the runner. Refuse a submission that could exceed it. For manual cards show remaining
   allowance and stop before the next card would cross it. A rate or scope change requires a new quote.
5. Test a new method on one shot with approved alternatives side by side. A whole-film trial was rejected.
   Use one take per job unless the director explicitly approves a multi-output card. Retry only misses.
   Fix the edit first, then inputs, reshoots and finally relighting. Early wardrobe changes cost twice
   when a shot was later replaced. If a provider declines, stop and report it. Never alter inputs to bypass
   a refusal. Check the provider record for charges
   or refunds (`film-seedance/references/routes-and-costs.md`, “Refusals and blocks”).

**Topaz video, checked 12 Dec 2026.** A standard [estimate](https://developer.topazlabs.com/reference/video/create-request/create-video-request.md)
uses no credits. [Acceptance](https://developer.topazlabs.com/reference/video/accept-request/accept-and-upload-video-request)
reserves credits. Show both bounds before the director approves acceptance. For the calculation and
upload checks use `film-finish/references/upscale.md` section 3.

## Ledger versus bill

Write one line per paid call to `09-takes/<supplier>/ledger.jsonl` beside the requests. Include date, service,
route, job ID, shot, seconds, list cost and status. Keep upscale records in `13-final/master/`.
On restart recover the queued job by ID. A second submission can incur a second charge. Keep the
provider's job record file; never delete it to start clean.
Quote actual spend only from the provider's usage page with date and source. One ledger showed $97.28
against a $93.15 bill. Append a correction and preserve the original line.

## Historical rates, unverified for new work

These old figures explain why the route and date matter. Never use them as defaults.
For current Flow rates and a worked plan see `film-flow/references/flow-facts.md`, “Credits”.

- In November 2026 the Higgsfield website used plan credits and some promotional seconds. Four
  four-second clips used 16 of about 21 remaining free seconds. Account tools used plan credits,
  with different perks possible. The API used a separate prepaid dollar balance. A credential limit
  returned 403 even with account credit. Check the route and its cap before assuming a balance is usable.
- The November 2026 record called Topaz status and balance calls free. Film 1 used 41 credits
  to 1080p plus 3 for a test, film 3 used 32, film 2 used 25 plus 2 for a 177-frame patch
  (93 new frames) and
  film 4 used 132 to 4K. Confirm the current quote and include tests and patches in the cap.

| Historical Seedance 2.5 route | Rate per second | Recorded |
|---|---|---|
| Higgsfield API, 720p | $0.2647 | November 2026 |
| Higgsfield API, 720p | $0.4622 | October 2026 |
| Higgsfield API, 1080p | $1.1372 | October 2026 |
| Replicate, 720p | $0.2312 or $0.9676 with video input | October 2026 |
| OpenRouter, 720p | about $0.23 | September to October 2026 |

The earlier notes also counted input seconds for video edits. Confirm how the selected route bills them.
