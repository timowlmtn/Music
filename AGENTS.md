# Music project

Use the Music repository root as the working directory. Read the root catalog and the relevant piece’s notes before
continuing earlier work.

## Catalog and piece notes

- Keep the root [README.md](README.md) as the catalog of the entire project. Give each piece a short description and
  link to its folder, piece README, current score or source materials, and playback command where available. Keep shared
  setup and playback instructions at the root.
- Keep detailed notes in a `README.md` in each piece’s folder. Document the process actually used, including
  transcription from a recording or score, arrangement work, or original composition. Link relevant sources, drafts, and
  current editions, and record musical decisions that help someone pick up the work. If a collection shares a score
  folder, give each piece a notes folder and link to the shared score files.
- Credit Tim Burns as composer of his original work under `My Music`. Acknowledge Asa Spring’s teaching or collaboration
  for a piece when the project notes or Tim identify his role. Attribute specific musical suggestions only when the
  source identifies who made them.
- When adding or revising a piece, update its README and its root catalog entry as needed. Check that the relative links resolve.
- When a task creates or replaces a current playable score, follow the [score registration skill](skills/register-score/SKILL.md).
  This includes format conversions and piano-only parts used in lessons. Before handing back the file, run
  `make check-score SCORE="<repository-relative score path>"` to verify the piece notes, catalog, and browser list.

## MIDI playback

Use the [MIDI Playback skill](.agents/skills/midi-playback/SKILL.md) to play scores, MIDI files, or individual notes and
chords. Run `.midi-runtime/python/bin/python tools/play_midi.py "<score or MIDI path>"` from the project root. Use the
latest MusicXML when auditioning a score after edits.

Keep drum backing as a separate percussion part in the through-written playback MusicXML. Identify it with the
`drum-backing-part` miscellaneous field. Omit the backing part from print PDFs and expose it in the browser player
through the optional **Include drums** checkbox.
