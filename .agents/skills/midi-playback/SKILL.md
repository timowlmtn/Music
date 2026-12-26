---
name: midi-playback
description: Play or render MIDI files, MusicXML scores, and specific notes or chords in the Music project using its local FluidSynth player. Use when asked to audition a score, compare a melody with the notation, play MIDI notes, or export playback from a current score.
---

Use the Music repository root as the working directory. The player and its local runtime are installed there. Find the piece and its Make target in the root README catalog, then check the piece’s README for the current score and any alternate editions.

- Run the cataloged Make target to play the current edition. To play a specific score or MIDI file through the Mac's selected audio output, use `.midi-runtime/python/bin/python tools/play_midi.py "<score or MIDI path>"`.
- Play a sequence of notes or chords with `.midi-runtime/python/bin/python tools/play_midi.py --notes C4 D4 E4 C4+E4+G4`. Pitch names use scientific pitch notation.
- Add `--midi-out "<path>.mid"` or `--wav-out "<path>.wav"` to keep an output. Add `--no-play` to export without speaker playback.
- When auditioning a recently edited score, use the current MusicXML. The player reads the written melody and accompaniment and excludes chord symbols from the playback notes. Wait for playback to finish when the user asks to play it.
- For inline playback in Codex, use the rendered WAV with its absolute path in the audio embed.

FluidSynth, the GeneralUser GS SoundFont, and Python packages live in the project's ignored `.midi-runtime/` directory. Use the project-local Python interpreter.
