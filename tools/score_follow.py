"""Engrave a score and align its noteheads with the WAV's MIDI timeline."""

from collections import Counter, defaultdict
from importlib.resources import files
import json
from pathlib import Path

import mido
import verovio

from drum_backing import DrumBacking


def write_score_manifest(score: Path, midi_path: Path, output: Path) -> None:
    toolkit = verovio.toolkit()
    toolkit.setResourcePath(str(files("verovio") / "data"))
    toolkit.setOptions(
        {
            "breaks": "auto",
            "pageWidth": 1700,
            "pageHeight": 2400,
            "pageMarginTop": 40,
            "pageMarginBottom": 40,
            "scale": 40,
            "adjustPageHeight": True,
            "header": "none",
            "footer": "none",
            "mnumInterval": 1,
        }
    )
    backing = DrumBacking.read(score)
    loaded = toolkit.loadData(backing.notation_xml()) if backing else toolkit.loadFile(str(score))
    if not loaded or not toolkit.getPageCount():
        raise ValueError("No notation pages could be engraved.")

    pages = [toolkit.renderToSVG(i) for i in range(1, toolkit.getPageCount() + 1)]
    midi = mido.MidiFile(midi_path)
    written = defaultdict(list)
    pitches = {}
    noteheads = {}
    measures = {}
    for event in toolkit.renderToTimemap({"includeMeasures": True}):
        tick = round(event["qstamp"] * midi.ticks_per_beat)
        written[tick].append(event)
        if "measureOn" in event:
            measure = event["measureOn"]
            measures[measure] = toolkit.getNotatedIdForElement(measure) or measure
        for note_id in event.get("on", ()):
            if note_id not in pitches:
                pitches[note_id] = toolkit.getMIDIValuesForElement(note_id).get("pitch")
                noteheads[note_id] = toolkit.getNotatedIdForElement(note_id) or note_id

    playback = defaultdict(list)
    tick = 0
    for message in mido.merge_tracks(midi.tracks):
        tick += message.time
        if message.type in ("set_tempo", "note_on", "note_off"):
            playback[tick].append(message)

    # Use the tempo map and note lifetimes of the MIDI that actually
    # generated the WAV. Engraving times can differ at tempo changes,
    # and a written notehead can be present without a separate attack.
    tempo = 500_000
    seconds = 0.0
    previous_tick = 0
    measure_id = None
    visible = set()
    sounding = Counter()
    frames = []
    measure_starts = []
    last_attack = None
    for tick in sorted(written.keys() | playback.keys()):
        seconds += mido.tick2second(tick - previous_tick, midi.ticks_per_beat, tempo)
        previous_tick = tick
        messages = playback.get(tick, ())
        previous_tempo = tempo
        for message in messages:
            if message.type == "set_tempo":
                tempo = message.tempo
            elif message.type == "note_on" and message.velocity:
                sounding[message.note] += 1
            else:
                sounding[message.note] -= 1
        for event in written.get(tick, ()):
            if "measureOn" in event:
                measure_id = measures[event["measureOn"]]
                pickup = last_attack
                if measure_starts and pickup is None:
                    pickup = max(measure_starts[-1][0], seconds - previous_tempo / 1_000_000)
                number = toolkit.getElementAttr(measure_id).get("n")
                measure_starts.append([
                    round(seconds, 6),
                    measure_id,
                    round(pickup, 6) if pickup is not None else None,
                    number,
                ])
                last_attack = None
            visible.difference_update(event.get("off", ()))
            visible.update(event.get("on", ()))
        if any(message.type == "note_on" and message.velocity for message in messages):
            last_attack = seconds

        active = sorted({noteheads[note_id] for note_id in visible if sounding[pitches[note_id]] > 0})
        if not frames or (measure_id, active) != tuple(frames[-1][1:]):
            frames.append([round(seconds, 6), measure_id, active])

    output.write_text(
        json.dumps({"pages": pages, "frames": frames, "measures": measure_starts}),
        encoding="utf-8",
    )
