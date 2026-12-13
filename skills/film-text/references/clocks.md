# Word and caption clocks

Use film-conform section 1 for frame origins and edit conversions. Write the frame rate and the
film frame of recording second zero into the data. Work on absolute, zero-based film frames
with exclusive ends. Do not subtract a sequence's start twice.

- Keep measured seconds fractional. For a word, use `ceil(onset × fps) + offsetFrames`.
  At 24 fps, 8.3334 s first appears on frame 201. Rounding would show it early on frame 200.
  If the measurement already includes the offset, use zero in the card builder and checker.
- The caption writer converts a film frame to `floor(frame × 1000 / fps)` milliseconds for **both**
  boundaries. Frame 20 at 30 fps becomes 00:00:00.666. Rounding one side can make adjacent cues overlap
  or lose a boundary. Validate against frames instead of converting the rounded stamps back as onsets.
- For a range that must contain a measured interval, round its start down and end up, then check
  neighbours. Keep this separate from the sung onset rule.
- Check the first word after an opener, a cut and the last word after a hold. A constant error suggests
  two origins. Growing error suggests the wrong frame rate. Rebuild after an edit that shifts either.
