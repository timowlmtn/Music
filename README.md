# Music

This is an agent-assisted music workshop led by Tim Burns. It brings together transcriptions made from recordings, scores, and tablature, arrangements for different voices and instruments, and original compositions developed through drafts, lessons, and rehearsals.

Tim makes the musical decisions and works with agents to turn source material and ideas into editable MusicXML scores, printable PDFs, and playback files. Each piece’s notes trace how it developed and credit the teachers and collaborators who contributed.

Start with the [catalog](#catalog) to find a piece and its scores. Open the README in the piece’s folder to see how it was made, or follow the [playback instructions](#setup-and-playback) to hear a score.

## Catalog

| Piece                         | Description                                                                                          | Folder and notes                                                                                                                | Current scores                                                                                                                                                                                                                                                                                                                                  | Playback                                                                                                         |
|-------------------------------|------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------|
| Week 1 — Reminiscence | A week of piano lessons on steady pulse and even tone, with a reusable warm-up. | [My Lessons](My%20Lessons/) · [Week 1 notes](My%20Lessons/Week%201%20-%20Reminiscence/README.md) | [Warm-up MusicXML](My%20Lessons/Week%201%20-%20Reminiscence/Piano-Warm-Up.musicxml) · [Warm-up PDF](My%20Lessons/Week%201%20-%20Reminiscence/Piano-Warm-Up.pdf) · [Piano part](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/Reminiscence%20-%20Piano.pdf) | `make piano-warm-up` |
| The Huron Carol               | F minor for lead alto and piano, with Wendat, French, and English.                                   | [Folder](Bruce%20Cockburn/The%20Huron%20Carol/) · [Notes](Bruce%20Cockburn/The%20Huron%20Carol/README.md)                       | [MusicXML](Bruce%20Cockburn/The%20Huron%20Carol/MusicXML/The%20Huron%20Carol%20-%20F%20Minor%20-%20Lead%20Alto%20and%20Piano.musicxml) · [PDF](Bruce%20Cockburn/The%20Huron%20Carol/PDF/The%20Huron%20Carol%20-%20F%20Minor%20-%20Lead%20Alto%20and%20Piano.pdf)                                                                                | `make huron-carol`                                                                                               |
| I Want To Be Lost             | Colin Meloy’s guitar-and-voice chord chart.                                                          | [Folder](Colin%20Meloy/I%20Want%20To%20Be%20Lost/) · [Notes](Colin%20Meloy/I%20Want%20To%20Be%20Lost/README.md)                 | [Editable chart](Colin%20Meloy/I%20Want%20To%20Be%20Lost/I%20Want%20To%20Be%20Lost.md) · [PDF](Colin%20Meloy/I%20Want%20To%20Be%20Lost/I%20Want%20To%20Be%20Lost%20-%20Guitar%20Chord%20Sheet.pdf)                                                                                                                                              | —                                                                                                                |
| The Mariner’s Revenge Song    | Spanish adaptation for voice and guitar in A minor.                                                  | [Folder](Colin%20Meloy/The%20Mariner%27s%20Revenge/) · [Notes](Colin%20Meloy/The%20Mariner%27s%20Revenge/README.md)             | [PDF](Colin%20Meloy/The%20Mariner%27s%20Revenge/la_venganza_del_marinero.pdf)                                                                                                                                                                                                                                                                   | —                                                                                                                |
| Ceremony                      | Voice and piano with optional drum backing and a three-page print score.                                                            | [Folder](Joy%20Division/Ceremony/) · [Notes](Joy%20Division/Ceremony/README.md)                                                 | [MusicXML](Joy%20Division/Ceremony/Ceremony%20-%20Voice%20and%20Piano.musicxml) · [PDF](Joy%20Division/Ceremony/Ceremony%20-%20Voice%20and%20Piano.pdf)                                                                                                                                                                                         | `make ceremony`                                                                                                  |
| This Woman’s Work | Kate Bush’s score in A♭ major for tenor and piano, with guitar chord symbols. | [Folder](Kate%20Bush/This%20Woman%27s%20Work/) · [Notes](Kate%20Bush/This%20Woman%27s%20Work/README.md) | [Tenor and piano MusicXML](Kate%20Bush/This%20Woman%27s%20Work/This%20Woman%27s%20Work%20-%20Ab%20Major.musicxml) · [Musicnotes PDF](Kate%20Bush/This%20Woman%27s%20Work/This%20Woman%27s%20Work%20-%20Ab%20Major%20-%20MN0063862.pdf) | `make this-womans-work` |
| Murder in the Starling Nation | Original song by Tim Burns. The full draft follows the verse, chorus, and bridge rehearsal work.     | [Folder](My%20Music/Muder%20in%20the%20Starling%20Nation/) · [Notes](My%20Music/Muder%20in%20the%20Starling%20Nation/README.md) | [MusicXML](My%20Music/Muder%20in%20the%20Starling%20Nation/Scores/Murder%20in%20the%20Starling%20Nation%20-%20Final.musicxml) · [PDF](My%20Music/Muder%20in%20the%20Starling%20Nation/Scores/Murder%20in%20the%20Starling%20Nation%20-%20Final.pdf)                                                                                             | `make murder-in-the-starling-nation`                                                                             |
| Hoppípolla                    | B♭-major SATB and piano in Icelandic and English, plus an English tenor solo edition.                | [Folder](Sigur%20Ros/Hoppipolla/) · [Notes](Sigur%20Ros/Hoppipolla/README.md)                                                   | [Icelandic SATB](Sigur%20Ros/Hoppipolla/Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano.pdf) · [English SATB](Sigur%20Ros/Hoppipolla/Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano%20-%20English.pdf) · [English tenor solo](Sigur%20Ros/Hoppipolla/Hoppipolla%20-%20Bb%20Major%20-%20Tenor%20Solo%20and%20Piano%20-%20English.pdf) | `make hoppipolla-satb` (or `make hoppipolla`), `make hoppipolla-satb-english`, or `make hoppipolla-solo-english` |
| The Layers                    | Tenor and piano setting of Stanley Kunitz’s poem using Ólafur Arnalds’s Loftið varð skyndilega kalt. | [Folder](Olafur%20Arnaulds/loftid-verdur-skyndilega-kalt/) · [Notes](Olafur%20Arnaulds/loftid-verdur-skyndilega-kalt/README.md) | [MusicXML](Olafur%20Arnaulds/loftid-verdur-skyndilega-kalt/The%20Layers%20-%20Tenor%20and%20Piano.musicxml) · [PDF](Olafur%20Arnaulds/loftid-verdur-skyndilega-kalt/The%20Layers%20-%20Tenor%20and%20Piano.pdf)                                                                                                                                 | `make the-layers`                                                                                                |
| Þú ert sólin                  | Ólafur Arnalds ensemble transcription by Adam Burgess.                                               | [Folder](Olafur%20Arnaulds/thu-ert-solin/) · [Notes](Olafur%20Arnaulds/thu-ert-solin/README.md)                                 | [Full score](Olafur%20Arnaulds/thu-ert-solin/01.%20pu%20ert%20solin%20-%20%28SCORE%29.pdf)                                                                                                                                                                                                                                                      | —                                                                                                                |
| Tunglið                       | Ólafur Arnalds ensemble transcription by Adam Burgess.                                               | [Folder](Olafur%20Arnaulds/tunglid/) · [Notes](Olafur%20Arnaulds/tunglid/README.md)                                             | [Full score](Olafur%20Arnaulds/tunglid/03.%20Tungli%2BU%CC%9B%20-%20%28SCORE%29.pdf)                                                                                                                                                                                                                                                            | —                                                                                                                |

### The Chopin Project

| Piece | Description | Folder and notes | Current scores | Playback |
| --- | --- | --- | --- | --- |
| Reminiscence | Ólafur Arnalds’s piano part based on Chopin’s C-sharp minor Nocturne. | [Folder](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/) · [Notes](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/README.md) | [Piano MusicXML](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/Reminiscence%20-%20Piano.musicxml) · [Piano PDF](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/Reminiscence%20-%20Piano.pdf) · [Full score](Olafur%20Arnaulds/The%20Chopin%20Project/Reminiscence/Reminiscence%20-%20Full%20Score.pdf) | `make reminiscence` |

### Island Songs

Ólafur Arnalds’s seven pieces share the [source score folder](Olafur%20Arnaulds/island-songs/).

| Piece     | Description                                                           | Folder and notes                                                                                                  | Current scores                                                                                     | Playback |
|-----------|-----------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------|----------|
| Árbakkinn | Piano and ensemble score with a spoken-poem cue.                      | [Folder](Olafur%20Arnaulds/island-songs/arbakkinn/) · [Notes](Olafur%20Arnaulds/island-songs/arbakkinn/README.md) | [PDF](Olafur%20Arnaulds/island-songs/01%20A%CC%81rbakkinn.pdf)                                     | —        |
| 1995      | Organ-led ensemble score.                                             | [Folder](Olafur%20Arnaulds/island-songs/1995/) · [Notes](Olafur%20Arnaulds/island-songs/1995/README.md)           | [PDF](Olafur%20Arnaulds/island-songs/02%201995.pdf)                                                | —        |
| Raddir    | Choral score with organ.                                              | [Folder](Olafur%20Arnaulds/island-songs/raddir/) · [Notes](Olafur%20Arnaulds/island-songs/raddir/README.md)       | [PDF](Olafur%20Arnaulds/island-songs/03%20Raddir.pdf)                                              | —        |
| Öldurót   | Synthesizer-led ensemble score.                                       | [Folder](Olafur%20Arnaulds/island-songs/oldurot/) · [Notes](Olafur%20Arnaulds/island-songs/oldurot/README.md)     | [PDF](Olafur%20Arnaulds/island-songs/04%20O%CC%88lduro%CC%81t.pdf)                                 | —        |
| Dalur     | Score with rubato and felt-piano directions.                          | [Folder](Olafur%20Arnaulds/island-songs/dalur/) · [Notes](Olafur%20Arnaulds/island-songs/dalur/README.md)         | [PDF](Olafur%20Arnaulds/island-songs/05%20Dalur.pdf)                                               | —        |
| Particles | Voice and piano in F major, with an earlier edition and source score. | [Folder](Olafur%20Arnaulds/island-songs/particles/) · [Notes](Olafur%20Arnaulds/island-songs/particles/README.md) | [PDF](Olafur%20Arnaulds/island-songs/06%20Particles%20-%20Voice%20and%20Piano%20-%20F%20Major.pdf) | —        |
| Doria     | One-page score for two player pianos.                                 | [Folder](Olafur%20Arnaulds/island-songs/doria/) · [Notes](Olafur%20Arnaulds/island-songs/doria/README.md)         | [PDF](Olafur%20Arnaulds/island-songs/07%20Doria.pdf)                                               | —        |

The song notes link to editable editions and rehearsal audio where available. A dash in the playback column indicates
that the repository has a PDF or chord chart for the piece and no Make target.

## Setup and playback

On macOS, install [uv](https://docs.astral.sh/uv/) and [Homebrew](https://brew.sh/), then run `make install` from the
project root. This sets up the Python environment, FluidSynth, and the GeneralUser GS SoundFont in the project’s
ignored `.midi-runtime/` directory. Run it again to restore missing dependencies. Run `make help` to list the playback
targets.

The [MIDI Playback skill](.agents/skills/midi-playback/SKILL.md) documents the workspace's player and runtime. The
Makefile invokes [tools/play_midi.py](tools/play_midi.py) with `.midi-runtime/python/bin/python`. The player reads
MusicXML with `music21`, converts written pitches to sounding pitches where needed, and exports MIDI. It checks the MIDI
with `mido`, renders it through FluidSynth and the GeneralUser GS SoundFont, and plays the result through macOS
`afplay`. Chord symbols and lyrics are score annotations. Playback uses the written notes.

To render a WAV without playing it through the speakers, run the target with `--no-play`.

```sh
make hoppipolla-satb PLAY_FLAGS='--no-play --wav-out /tmp/hoppipolla.wav'
```

Use `--midi-out` to keep a MIDI file. The output path must be new.

### Browser WAV player

Run `make` or `make play` from the project root to launch the Streamlit WAV player. The launch target uses
[uv](https://docs.astral.sh/uv/) to install the app dependencies and the existing MIDI runtime to render WAVs.

```sh
make play
```

Open [the local player](http://127.0.0.1:8501). Pick a song, wait for **Ready**, and press **Play** for a four-beat
count-in. **Pause** holds your place and freezes the vertical score cursor. Press **Play** again to resume.
The single arrows cue one measure away, and the double arrows cue eight in playback order. The score marks the
destination and places the cursor on the last note that starts in the preceding measure. If that measure has no
new note, the player gives up to a beat of lead-in. The first measure uses the four-count cue. **Stop** rewinds to
the count-in. **Tempo** adjusts both the count-in and the music as a percentage of the original playback tempo.
For scores with drum backing, check **Include drums** to hear the drums in the mix.
The **Score** panel numbers the first measure on each line, highlights the sounding notes, and follows the cursor
once the music enters. Choose **Full screen**
to expand the score and keep the playback controls visible. Press **Esc** or choose **Exit full screen** to return.

The song list comes from `make list-scores`, so new score targets in `PLAY_TARGETS` appear automatically. Rendered WAVs
are reused during the app session and stored in an ignored temporary folder.
