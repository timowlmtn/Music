# Hoppípolla

*Hoppípolla* by Sigur Rós, from *Takk…*, arranged in B♭ major for SATB choir and piano. The final English edition uses a singable English lyric underlay fitted to the Icelandic SATB arrangement. The English and Icelandic full scores share the same pitches, rhythms, and measure numbers.

## Sources

- **Published piano score.** The licensed Musicnotes piano edition in B♭ major, catalogue **MN0074710_D2**, supplied the piano accompaniment, the upper-staff melody, and the printed tempo of quarter note = 72. The score credits Jón Þór Birgisson, Georg Hólm, Kjartan Sveinsson, and Orri Páll Dýrason. [Musicnotes piano PDF](Hoppipolla%20-%20Bb%20Major%20-%20MN0074710_D2.pdf)
- **Icelandic lyrics and chord chart.** The supplied guitar chart gave us the words and phrase order. Its chords sit a semitone above the piano edition, so we matched the chart’s D♯m opening to Dm in the piano and used the piano notation for timing. [Guitar chord and lyric PDF](hoppipolla%20chords.pdf)
- **Title translation.** Sigur Rós gives the English meaning of *Hoppípolla* as “jumping into puddles.” [Sigur Rós official site](https://sigurros.com/news/2005/hopppolla-video/)
- **English meaning reference.** The side-by-side fan translation helped check the imagery and the sense of the chorus. We adapted the wording to the score’s syllable counts, stresses, and held vowels. The English underlay is a rehearsal adaptation. [LyricsTranslate](https://lyricstranslate.com/en/hopppolla-hoppipolla.html)

## Versions

| Version | What it contains | Files |
| --- | --- | --- |
| Piano with Icelandic lyrics | First lyric underlay on the upper piano melody, with phrase cues where the piano score alone left the vocal timing open. This draft retains the longer piano intro. | [PDF](Hoppipolla%20-%20Bb%20Major%20-%20Piano%20with%20Lyrics.pdf) · [MusicXML](Hoppipolla%20-%20Bb%20Major%20-%20Piano%20with%20Lyrics.musicxml) |
| Icelandic SATB and piano | Full choir arrangement, including the chorus overlaps, bass octave doubling, and Bass 2 divisi. | [PDF](Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano.pdf) · [MusicXML](Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano.musicxml) · [Tenor part](Hoppipolla%20-%20Bb%20Major%20-%20Tenor%20Part.musicxml) |
| **Final English SATB and piano** | Singable English underlay with a compact five-page print layout. The standalone English tenor part follows the full score’s measure numbers. | [PDF](Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano%20-%20English.pdf) · [MusicXML](Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano%20-%20English.musicxml) · [Tenor part](Hoppipolla%20-%20Bb%20Major%20-%20Tenor%20Part%20-%20English.musicxml) · [WAV](Hoppipolla%20-%20Bb%20Major%20-%20SATB%20and%20Piano%20-%20English.wav) |
| **English tenor solo and piano** | A single singer takes the chorus calls and answers. Two complete choruses fill the piano outro, and the final “feet” resolves over the held B♭ chord. | [PDF](Hoppipolla%20-%20Bb%20Major%20-%20Tenor%20Solo%20and%20Piano%20-%20English.pdf) · [MusicXML](Hoppipolla%20-%20Bb%20Major%20-%20Tenor%20Solo%20and%20Piano%20-%20English.musicxml) |

## How the arrangement developed

1. **Align the Icelandic text.** We used the upper piano voice as the melody and anchored the first verse to the Dm entrance. The first piano overlay placed that entrance at measure 16. For the choir edition, we shortened the introduction by four bars and kept the opening piano figure and final lead-in. The tenor now enters in **measure 12** after eleven piano bars. The tenor sings the upper melody an octave lower, with a top note of G4.
2. **Turn the chorus into call and response.** The tenor sings the first title phrase alone in **measure 29** and holds the last syllable into the soprano and alto answer in **measure 30**. In **measure 33**, the basses descend from A3 to C3 on the soaking-wet phrase while the tenors repeat the title call, opening with B♭3 against A3. In **measure 34**, the altos start the reproach melody with a soprano descant while the tenors and basses sustain through beat 3. All four parts sound together on beats 2 and 3.
3. **Build the choir over the piano outro.** In **measures 37–43**, the basses double the tenors an octave lower. Wherever the sung bass line has an F, the Bass 2 divisi adds B♭2 with the same rhythm and ties. The independent bass harmony returns in **measure 44**.
4. **Give each section a solo call before the close.** In **measures 48–51**, tenor, alto, soprano, and bass take one call each. The four parts reunite in **measures 52–56** for the final boots phrase. The choir opens the phrase at **ff** and tapers to **pp** on a held B♭-major chord.
5. **Fit English words to the completed score.** “Jump in puddles” fits the four-note title call. “Soaked from head to toe” fits the five-note bass call. The reproach uses “No boots on our feet,” and the longer refrain uses “With no boots on our feet.” We fitted the English verse to the existing note attacks and repaginated the PDF to five pages, with the solo exchange and final chorus together on page 5.
6. **Make a tenor solo edition.** We sequenced the overlapping choral phrases for one singer and kept the shortened intro and measure 12 entrance. The outro now carries complete choruses in **measures 40–47** and **48–56**, with a piano answer after the first title call and an extra sung echo in the reprise. The solo range is F3–G4.

## Score preparation and playback

The PDF skill guided inspection of the source score and proofing of the finished pages. A one-off Python conversion used `pdfplumber` to read the piano notation from the PDF and `xml.etree.ElementTree` to write and edit MusicXML. Verovio engraved the choral score, and `svglib` and ReportLab assembled the print PDF. The MusicXML is the editable score for future revisions.

From the repository root, run `make hoppipolla-solo-english` for the tenor solo, `make hoppipolla-satb-english` for the English choir score, or `make hoppipolla-satb` for the Icelandic choir score. The project’s MIDI Playback skill documents the Python runtime. The player uses `music21` to convert the score to MIDI and FluidSynth with the GeneralUser GS SoundFont to render the piano and voice patches. [MIDI Playback skill](../../.agents/skills/midi-playback/SKILL.md) · [Python player](../../tools/play_midi.py)

The English WAV is a **3:09 stereo rehearsal render at 44.1 kHz**. The choir patches sound the written pitches. The English words are in the PDF and MusicXML. To render a fresh copy, choose an unused output path and run this command from the repository root.

```sh
make hoppipolla-satb-english PLAY_FLAGS='--no-play --wav-out /tmp/hoppipolla-english.wav'
```

## Original conversion notes

The PDF skill guided visual review of the official piano PDF and the lyric overlay. A one-off Python conversion used `pdfplumber` to read the score's embedded noteheads, stems, beams, staff lines, and barlines. Python's `xml.etree.ElementTree` wrote the piano MusicXML and then added four independent vocal parts for the choir arrangement. Verovio engraved the SATB MusicXML, and Python used `svglib` and ReportLab to lay out the printable score.

The eleven-measure piano intro keeps the opening and the final piano lead-in. The tenor enters over Dm in measure 12 and uses the lower octave discussed for rehearsal. In the chorus, the tenor calls in measure 29 and holds the last syllable into the soprano and alto answer in measure 30. The tenor calls again over the bass entrance in measure 33. The altos then carry the response under a soprano descant. The choir builds to SATB over the piano outro. The four solo calls occupy measures 48–51, followed by the shared closing phrase and diminuendo. The standalone tenor MusicXML uses the same measure numbers as the full score.
