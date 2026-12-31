#!/usr/bin/env python3
"""Play notes or a local score through the Music project's FluidSynth runtime."""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from subprocess import CalledProcessError, run
from tempfile import TemporaryDirectory

import mido
from music21 import chord, converter, harmony, instrument, note, stream, tempo

from drum_backing import DrumBacking


PROJECT = Path(__file__).resolve().parents[1]
RUNTIME = PROJECT / ".midi-runtime"
SYNTH = RUNTIME / "synth/bin/fluidsynth"
SOUNDFONT = RUNTIME / "soundfonts/GeneralUser-GS.sf2"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, help="MIDI, MusicXML, or compressed MusicXML file")
    parser.add_argument("--notes", nargs="+", metavar="PITCH", help="Play notes like C4 D4 E4 or chords like C4+E4+G4")
    parser.add_argument("--midi-out", type=Path, help="Keep a MIDI copy at this path")
    parser.add_argument("--wav-out", type=Path, help="Keep the synthesized audio at this path")
    parser.add_argument("--no-play", action="store_true", help="Export without playing through the speakers")
    parser.add_argument("--with-drums", action="store_true", help="Mix in the score's optional drum backing")
    args = parser.parse_args()

    if (args.source is None) == (args.notes is None):
        parser.error("supply one score file or use --notes")
    if args.no_play and not (args.wav_out or args.midi_out):
        parser.error("--no-play requires at least one output path")
    if args.source and not args.source.is_file():
        parser.error(f"source file does not exist: {args.source}")
    for output, extensions in [(args.midi_out, {".mid", ".midi"}), (args.wav_out, {".wav"})]:
        if output:
            if output.suffix.lower() not in extensions:
                parser.error(f"incorrect output extension: {output}")
            if output.exists():
                parser.error(f"output already exists: {output}")
            if not output.parent.is_dir():
                parser.error(f"output folder does not exist: {output.parent}")

    needs_audio = args.wav_out or not args.no_play
    if needs_audio and not (SYNTH.is_file() and SOUNDFONT.is_file()):
        parser.error(f"FluidSynth or its SoundFont is missing under {RUNTIME}")

    with TemporaryDirectory(prefix="music-midi-") as folder:
        midi = Path(folder) / "playback.mid"
        backing = None
        if args.notes:
            score = stream.Stream([tempo.MetronomeMark(number=100), instrument.Piano()])
            for token in args.notes:
                pitches = token.split("+")
                event = chord.Chord(pitches) if len(pitches) > 1 else note.Note(pitches[0])
                score.append(event)
            score.write("midi", fp=str(midi), addStartDelay=False)
        elif args.source.suffix.lower() in {".mid", ".midi"}:
            midi = args.source.resolve()
        elif args.source.suffix.lower() in {".musicxml", ".xml", ".mxl"}:
            backing = DrumBacking.read(args.source)
            score = (
                converter.parseData(backing.notation_xml(), format="musicxml")
                if backing else converter.parse(str(args.source), forceSource=True)
            )
            # Chord annotations sit above the score. The written piano part supplies the voicing.
            for symbol in list(score.recurse().getElementsByClass(harmony.ChordSymbol)):
                symbol.activeSite.remove(symbol)
            # A mixed score can contain both written tenor pitches and sounding piano pitches.
            score.toSoundingPitch(inPlace=True)
            score.write("midi", fp=str(midi), addStartDelay=False)
        else:
            parser.error("supported score formats are .mid, .midi, .musicxml, .xml, and .mxl")

        midi_file = mido.MidiFile(midi)
        if args.with_drums:
            if backing is None:
                parser.error("this score has no optional drum backing")
            backing.add_to_midi(midi_file)
            midi_file.save(midi)
        if not any(message.type == "note_on" and message.velocity for track in midi_file.tracks for message in track):
            parser.error("the MIDI contains no playable notes")

        if needs_audio:
            wav = Path(folder) / "playback.wav"
            try:
                run([str(SYNTH), "-n", "-i", "-q", "-T", "wav", "-r", "44100",
                     "-g", "0.55", "-F", str(wav), str(SOUNDFONT), str(midi)], check=True)
            except CalledProcessError as exc:
                parser.exit(1, f"FluidSynth could not render the audio: {exc}\n")
        if args.midi_out:
            copyfile(midi, args.midi_out)
            print(f"MIDI saved to {args.midi_out}", flush=True)
        if args.wav_out:
            copyfile(wav, args.wav_out)
            print(f"Audio saved to {args.wav_out}", flush=True)
        if not args.no_play:
            run(["/usr/bin/afplay", str(wav)], check=True)


if __name__ == "__main__":
    main()
