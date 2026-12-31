"""Read the optional drum backing embedded in a through-written MusicXML score."""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET

import mido


@dataclass(frozen=True)
class DrumBacking:
    score: ET.Element
    definition: ET.Element
    part: ET.Element

    @classmethod
    def read(cls, path: Path) -> "DrumBacking | None":
        if path.suffix.lower() not in {".musicxml", ".xml"}:
            return None
        try:
            score = ET.parse(path).getroot()
        except ET.ParseError as error:
            raise ValueError(f"Could not read MusicXML from {path.name}: {error}") from error
        part_id = score.findtext("./identification/miscellaneous/miscellaneous-field[@name='drum-backing-part']")
        if part_id is None:
            return None
        definition = score.find(f"./part-list/score-part[@id='{part_id}']")
        part = score.find(f"./part[@id='{part_id}']")
        if definition is None or part is None:
            raise ValueError(f"Drum backing part {part_id} is missing from {path.name}.")
        score.find("part-list").remove(definition)
        score.remove(part)
        return cls(score, definition, part)

    def notation_xml(self) -> str:
        return ET.tostring(self.score, encoding="unicode")

    def add_to_midi(self, midi: mido.MidiFile) -> None:
        # MusicXML numbers percussion pitches from 1. GM and mido number them from 0.
        pitches = {
            item.get("id"): int(item.findtext("midi-unpitched")) - 1
            for item in self.definition.findall("./midi-instrument")
        }
        events = []
        position = Fraction(0)
        divisions = 1
        for measure in self.part.findall("measure"):
            divisions = int(measure.findtext("./attributes/divisions", str(divisions)))
            for item in measure:
                if item.tag in {"backup", "forward"}:
                    position += Fraction(int(item.findtext("duration")), divisions) * (-1 if item.tag == "backup" else 1)
                if item.tag != "note":
                    continue
                duration = Fraction(int(item.findtext("duration")), divisions)
                if item.find("chord") is None:
                    onset = position
                    position += duration
                if item.find("unpitched") is None:
                    continue
                instrument = item.find("instrument")
                if instrument is None or instrument.get("id") not in pitches:
                    raise ValueError("A drum note is missing its unpitched MIDI instrument.")
                pitch = pitches[instrument.get("id")]
                velocity = min(127, max(1, round(float(item.get("dynamics", "100")) * 0.9)))
                events.extend(((onset, velocity, pitch), (onset + duration, 0, pitch)))

        track = midi.add_track(name="Drum Set")
        previous = 0
        for instant, velocity, pitch in sorted(events):
            tick = round(instant * midi.ticks_per_beat)
            track.append(mido.Message(
                "note_on" if velocity else "note_off",
                channel=9, note=pitch, velocity=velocity, time=tick - previous,
            ))
            previous = tick
