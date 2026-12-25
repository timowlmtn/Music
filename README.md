# Music

Run `make` from the project root to list the current playback scores.

| Command | Score |
| --- | --- |
| `make hoppipolla-satb` (or `make hoppipolla`) | Hoppípolla in B♭ major, Icelandic SATB choir and piano |
| `make hoppipolla-satb-english` | Hoppípolla in B♭ major, English SATB choir and piano |
| `make hoppipolla-solo-english` | Hoppípolla in B♭ major, English tenor solo and piano |
| `make huron-carol` | The Huron Carol in F minor, lead alto and piano |
| `make murder-in-the-starling-nation` | Murder in the Starling Nation, full final score |
| `make the-layers` | The Layers, tenor and piano, based on Loftið varð skyndilega kalt |

Each target points to the current arrangement. The individual Starling Nation sections, older Huron Carol editions, and the source ensemble score for The Layers remain in their song folders. The other scores currently available only as PDFs need MusicXML or MIDI before the Python player can use them.

## Playback

The [MIDI Playback skill](.agents/skills/midi-playback/SKILL.md) documents the workspace's player and runtime. The Makefile invokes [tools/play_midi.py](tools/play_midi.py) with `.midi-runtime/python/bin/python`. The player reads MusicXML with `music21`, converts written pitches to sounding pitches where needed, and exports MIDI. It checks the MIDI with `mido`, renders it through FluidSynth and the GeneralUser GS SoundFont, and plays the result through macOS `afplay`. Chord symbols and lyrics are score annotations. Playback uses the written notes.

To render a file without playing it through the speakers:

```sh
make hoppipolla-satb PLAY_FLAGS='--no-play --wav-out /tmp/hoppipolla.wav'
```

Use `--midi-out` to keep a MIDI file. The output path must be new.

## Hoppípolla conversion

The PDF skill guided visual review of the official piano PDF and the lyric overlay. A one-off Python conversion used `pdfplumber` to read the score's embedded noteheads, stems, beams, staff lines, and barlines. Python's `xml.etree.ElementTree` wrote the piano MusicXML and then added four independent vocal parts for the choir arrangement. Verovio engraved the SATB MusicXML, and Python used `svglib` and ReportLab to lay out the printable score.

The eleven-measure piano intro keeps the opening and the final piano lead-in. The tenor enters over Dm in measure 12 and uses the lower octave discussed for rehearsal. In the chorus, the tenor calls in measure 29 and holds the last syllable into the soprano and alto answer in measure 30. The tenor calls again over the bass entrance in measure 33. The altos then carry the response under a soprano descant. The choir builds to SATB over the piano outro. The four solo calls occupy measures 48–51, followed by the shared closing phrase and diminuendo. The standalone tenor MusicXML uses the same measure numbers as the full score.
