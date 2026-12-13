# Repair one cause

Use [failure examples](../references/failures.md) to locate the first bad frame.
If the problem is already in the input, repair that input before changing the motion.
For a new framing rewrite the whole prompt. Otherwise remove the invitation to the error
and change one clause. Use `add` for an addition. For a replacement change the recorded
prompt file, keeping the earlier version with its round. Keep the original ending last. Stay within 60 to
140 words: a repair that adds a clause cuts another (the state to keep may be said twice, as a fact and as “never …”).

## Clauses to adapt

- An unwanted turn changed the face. “Her eyes stay ahead and the clip stays on the viewer's right.”
- A sliding hand gained a reflection. “The hand stays pressed flat against the glass throughout.”
- A bending prop changed model. “The one rigid cassette keeps its shape throughout.”
- A second remote appeared. See [the list example](regen.json.tmpl).

## Note for the round review

Write the evidence in `09-takes/reviews/TAKES-rNN.md`. Cite that verdict or note in the repair list.
Recheck the joined prompt and keep the timing unless the review changes it.

```json
{
  "id": "S020",
  "why": "Both takes turn past the camera at frame 24. A second clip appears in frames [64,81).",
  "promptChange": "Replace the glance with a fixed forward gaze.",
  "stillChange": null,
  "stopgap": "S020-t01 frames [3,23) at 1x.",
  "needsDirector": "Drop the glance?"
}
```

Record the director's answer before a change of action. See [rounds](../references/rounds.md).
