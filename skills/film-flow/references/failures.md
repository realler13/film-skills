# How Veo takes fail, and the rule each failure left

Each row: what was seen, the shot type that taught it, the cause, and the fix that worked. Rows 1 to 12 are
from film 2 (Veo 3.1 in Flow, November 2026, five rounds); rows 13 to 19 are standing lessons from the
earlier films of the same open character, made with several video models, and row 20 is from film 1. Use it
two ways: before writing a prompt (which rows apply to this shot type?) and when a take comes back wrong
(find the row, apply the fix, change one clause).

## Identity

| # | Seen | Shot type | Cause | Fix |
|---|---|---|---|---|
| 1 | The head turns and the face changes: a second hair clip, the clip beside the streak, an earring in place of the headset, a rounder made-up face. Four takes, four misses. | A walk in profile, tracked from the side | The prompt asked for a glance at the lens ("glances sideways into the lens", then "only her eyes flick to the lens and back"). Veo turned the whole head, and the turn redrew her. | A prompt that asks for no look at all and says where the eyes stay: "Her head stays as in the first frame, her star clip toward the camera, and her eyes stay ahead; she never looks into the lens. Her face stays the face of the first frame." Dropping the glance was a creative change, so the director approved it first. |
| 2 | The face is another woman's, or rounder and without its marks, half a second in. | A walk toward the camera, framed hair to boots; a full-length stage shot | The face in the first frame was too small: about 65 px tall, eye corners about 38 px apart at 720p. | Re-make the still from mid-thigh up (eye corners at least 75 px apart at 1280x720), name the face in the prompt and add "Her face stays the face of the first frame." The re-framed walk held for all 192 frames. Where the wide framing matters, use a reference-capable model (film-seedance) or crop a closer take in the edit. |
| 3 | The face drifts when the person turns toward the camera mid-take. | Any shot that starts in profile or from behind | Identity lives in the first frame; a side the frame does not show is invented. | Start face-on in the still if the face must be seen; otherwise keep the head as in the first frame. |
| 4 | The person was not one person across shots (another face, a mark on the wrong side). | Shots inherited from a first cut, stills written from text per shot | No shared reference. | Not a Veo fault: every still of the character is an edit from the face sheet with the place and the outfit as images (film-stills, film-characters). |
| 5 | A face drifting younger and rounder. | Several close and medium shots | Model habit; the word "young" and smiling prompts push it. | Reject those takes. State an adult age once; never write "young". |

## Motion and time

| # | Seen | Shot type | Cause | Fix |
|---|---|---|---|---|
| 6 | The take moves until source frame 107 of 192, then stands on its last picture for the final second. | A first-person shot at a gate with a door beyond: the flaps had to open, so a last frame was given | A forced last frame: the model arrives, then parks. | Use a last frame only where a move must land. Cut before the dead tail, or continue from the parked frame with a new take and join the two with a 6-frame dissolve (SKILL.md section 7). |
| 7 | Sung lines too slow: an eight-word line about twice too slow, twice; two hooks back to back with about 0.9 s of rest between them, so no single speed fits. | Sung close-ups and medium shots | Veo cannot hear the song and sings in its own time. | A single short hook is fine in Veo (within about 3 frames at 0.91x to 1.14x), placed by the lips. Anything faster, longer or back to back goes to film-seedance with the vocal stem. Never cut a take into pieces at mixed speeds. |
| 8 | The gag never happens: fingers curl into a claw, the hand slides or jumps (reads as a cut), a second hand enters, a face is reflected in the glass, the hand dissolves. Three takes, three misses. | An extreme close-up of a hand with six digits tapping glass | An exact, tiny, countable action on an unusual hand. | Stop rolling. The still with a slow code push (18 frames in the cut) and graphics carried the joke. No last frame was used on purpose: "a last frame would let Veo spread them over 8 s." |
| 9 | Frame steps 1.8 to 4 times their neighbours inside a take (a small jump). | A lobby shot, a stage shot | Seams inside the generated take. | Watch at speed; choose an in-point past the jump. |
| 10 | The first second only eases out of the still; frame 0 is sharper than what follows. | Every take | The input frame is copied, then the model's own rendering takes over. | Never show the first two frames; plan `useFrom` after the first second. (A continuation is the exception: its frame 0 is the earlier take's own frame.) |

## Things that appear

| # | Seen | Shot type | Cause | Fix |
|---|---|---|---|---|
| 11 | A moon slides across a phone screen; scenery words appear as objects. | A static insert of a phone on a table; a wide hall | "A drifting warm reflection" was obeyed as a moving light; adjectives are taken literally ("a vast dark industrial hall lit by amber and green lamps" was trimmed to "a dark industrial hall"). | Remove from the still whatever could drift; write a prompt in which nothing moves ("For all eight seconds nothing in the picture moves … with no moon"). Fewer adjectives. |
| 12 | A flame in front of the lips; a second microphone capsule; a headset and a stand microphone together; puffs of mist; a stranger walking through; real brand lettering on a vehicle. | Close-ups, a street shot, a vehicle | Unasked additions; a prop described both in the subject and in the look; a lyric that named a brand. | Retrim past it where it is brief. Otherwise fix the still with a one-change edit (film-stills) and state the count: "One microphone only", "No other people", "No mist". A prop belongs to the look's text, written once. A real mark in frame goes to the director as a possible brand issue. |
| 13 | Lettering appears on a prop. | Props with a named colour | Colour names turn into lettering (one colour's name was printed on the prop). | The plain colour and "plain, no lettering". |
| 14 | Garbled text on a screen or sign. | Any screen, interface, headline | Video models cannot write. | Plain screens in the still and the take; text and interface in code (film-graphics, film-text). |
| 15 | Teeth where the mouth should be shut. | Silent close-ups | The word "teeth" in the prompt. | Never write it; "her lips stay closed" from a closed-lip first frame. |
| 16 | A border or lettering carried through the take. | Any | A drawn frame line or mark in the still. | Trim or re-make the still. |

## Performance and camera

| # | Seen | Shot type | Cause | Fix |
|---|---|---|---|---|
| 17 | A stiff, cold performance. | Performance shots | Posture rules and mood words in every take. | Movement in every take, one mood word at most; a posture rule belongs only to the take it fixed. |
| 18 | The camera wanders without reason. | Any | No camera sentence, or several moves. | One dominant move with a reason, resting before the cut, or "locked-off camera". |
| 19 | A dissolve or double exposure inside a first-and-last-frame take; a jump at a continuation seam. | First and last frame; continuation | The two frames were made separately and do not share a camera; the continuation started on an edited still (one was 1.7% larger) instead of the earlier take's frame. | The last frame is an edit of the first still. A continuation starts on the earlier take's own frame. |
| 20 | Every fifth frame repeats. | Any 24 fps take in a 30 fps film (film 1) | The conform repeats frames. | Not a fault: trackers must hold still on the repeats, and an upscale check must confirm the repeats survive (film-conform, film-graphics). |

## When the fix is not a prompt

In the order of cost, as film 2's audit applied them: another in or out point in the same take (speed within
0.9x to 1.1x); another take already on disk; for shots with no person, a slow push in code; a new take from
the frozen frame; a new still; another model. A fault that shows twice goes into the rules file (`AGENTS.md`) and the look
data, not only into one prompt (two microphones became the rule "one microphone per shot").

## Seen on films 3 and 4 (the model shown as Omni 1.2 in Flow, November 2026)

| # | Seen | Shot type | Cause | Fix |
|---|---|---|---|---|
| 21 | A made-up second object: a remote in each hand, a second tub, a second zip pull, a second chip. | Hands with a prop; an action that repeats | The model fills an empty hand or repeats an action. | A clause that names what stays fixed and where the other hand is ("the remote never leaves her right hand and the left stays empty on the armrest"). A 4 s take. If it repeats: an end frame to land on. |
| 22 | A hand-held prop reshaped during the take (a cassette bends, a set changes proportions). | Any take with a rigid prop that moves | Nothing says it is rigid. | "One rigid cassette throughout"; check the start frame's prop against its sheet first. |
| 23 | An object changes model between shots (a truck). | An object seen in several clips | Each start frame drew its own. | One sheet per prop, attached to every still that shows it (film-characters). Not a prompt fault. |
| 24 | A blade or pencil morphs for the first second. | Thin objects near a hand | The ease out of the still. | Trim past it; plan the window after the first second. |
| 25 | Extra crew, a second camera or a second person walks in. | Wide interiors, anything that reads as a set | The model completes the scene. | "No other people enter the frame"; 4 s where possible. |
| 26 | Lettering bends in motion. | Signs and labels that survived in the still | Models cannot hold lettering. | Use only the frames where it holds, or a code move on the still; better, a blank surface and code-drawn text. |
| 27 | A take "made without its start frame": another cast, another room. | Any clip, by accident at the browser | The frame was not attached, or the wrong one was. | On intake, match every take's first frame to its still and look at the score (film-takes). |
| 28 | The face changes ethnicity in every take, across two rounds. | A medium shot with the face small or turned | Identity lives in the first frame and the face was too small there. | A new start frame with the face larger and anchored to the face sheet, plus "exactly as in the first frame; her face does not change" (film-characters). |
| 29 | Feet slide or the person steps away from their mark. | A standing action | Nothing fixes the position. | "Both feet stay on the spot of the first frame." |

Matching a take's first frame to its still proves where it started. It says nothing about what the model added
during the motion: every take is read as frames, not only matched.
