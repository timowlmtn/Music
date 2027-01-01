"""Local Streamlit player for the scores in the Music Makefile."""

from dataclasses import dataclass
from hashlib import sha256
from math import sin, tau
from pathlib import Path
import shlex
from struct import pack
import subprocess
from tempfile import TemporaryDirectory
import wave

import mido
import streamlit as st

from drum_backing import DrumBacking
from score_follow import write_score_manifest


TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
PLAYER_KEY = "wav_player"
COUNT_IN_BEATS = 4


@dataclass(frozen=True)
class Score:
    target: str
    label: str
    path: str


def run_make(*args: str) -> str:
    result = subprocess.run(
        ["make", "-s", *args], cwd=PROJECT, capture_output=True, text=True
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or "Make failed.")
    return result.stdout


def available_scores() -> dict[str, Score]:
    scores = {}
    for row in run_make("list-scores").splitlines():
        target, label, path = row.split("\t")
        scores[target] = Score(target, label, path)
    return scores


@st.cache_resource
def audio_cache() -> TemporaryDirectory:
    static = TOOLS / "static"
    static.mkdir(exist_ok=True)
    return TemporaryDirectory(prefix="wav-player-", dir=static)


def opening_beat_seconds(midi: Path) -> float:
    tempo = 500_000  # Default MIDI tempo until the first set_tempo event.
    for message in mido.MidiFile(midi).merged_track:
        if message.time:
            break
        if message.type == "set_tempo":
            tempo = message.tempo
    return tempo / 1_000_000


def add_count_in(source: Path, destination: Path, beat_seconds: float) -> None:
    with wave.open(str(source), "rb") as audio, wave.open(str(destination), "wb") as output:
        if audio.getsampwidth() != 2:
            raise ValueError("The count-in requires a 16-bit PCM WAV.")
        output.setparams(audio.getparams())
        sample_rate = audio.getframerate()
        channels = audio.getnchannels()
        beat_frames = round(beat_seconds * sample_rate)
        click_frames = min(beat_frames, round(0.035 * sample_rate))

        for beat in range(COUNT_IN_BEATS):
            frequency = 1_440 if beat == 0 else 1_080
            click = b"".join(
                pack("<h", int(9_000 * sin(tau * frequency * frame / sample_rate)
                               * (1 - frame / click_frames) ** 3)) * channels
                for frame in range(click_frames)
            )
            output.writeframesraw(click + bytes(2 * channels * (beat_frames - click_frames)))

        while block := audio.readframes(32_768):
            output.writeframesraw(block)


def render_wav(score: Score, *, with_drums: bool = False) -> tuple[Path, float]:
    digest = sha256()
    for source in (
        PROJECT / score.path, PROJECT / "Makefile", TOOLS / "play_midi.py",
        TOOLS / "drum_backing.py", Path(__file__),
    ):
        digest.update(source.read_bytes())

    cache = Path(audio_cache().name)
    variant = "-with-drums" if with_drums else ""
    wav = cache / f"{score.target}-{digest.hexdigest()[:20]}{variant}.wav"
    midi = wav.with_suffix(".mid")
    if not wav.is_file() or not midi.is_file():
        with TemporaryDirectory(dir=cache) as render_dir:
            output = Path(render_dir) / "score.wav"
            midi_output = output.with_suffix(".mid")
            flags = shlex.join(
                ("--no-play", "--wav-out", str(output), "--midi-out", str(midi_output))
            ).replace("$", "$$")
            if with_drums:
                flags += " --with-drums"
            run_make(score.target, f"PLAY_FLAGS={flags}")
            counted = output.with_name("counted.wav")
            add_count_in(output, counted, opening_beat_seconds(midi_output))
            midi_output.replace(midi)
            counted.replace(wav)
    with wave.open(str(wav), "rb") as audio:
        sample_rate = audio.getframerate()
    beat_frames = round(opening_beat_seconds(midi) * sample_rate)
    return wav, COUNT_IN_BEATS * beat_frames / sample_rate


def render_sheet(score: Score, wav: Path) -> Path:
    revision = sha256((TOOLS / "score_follow.py").read_bytes()).hexdigest()[:10]
    manifest = wav.with_name(f"{wav.stem}-{revision}.json")
    if not manifest.is_file():
        with TemporaryDirectory(dir=wav.parent) as render_dir:
            output = Path(render_dir) / manifest.name
            write_score_manifest(PROJECT / score.path, wav.with_suffix(".mid"), output)
            output.replace(manifest)
    return manifest


def static_url(asset: Path) -> str:
    return f"app/static/{asset.parent.name}/{asset.name}"


def main() -> None:
    st.set_page_config(page_title="Music Player", layout="wide")
    st.title("Music Player")
    if not st.get_option("server.enableStaticServing"):
        st.error("Start Streamlit with `--server.enableStaticServing true` to serve the WAV files.")
        return

    try:
        scores = available_scores()
    except (OSError, RuntimeError, ValueError) as error:
        st.error(f"Could not read the Makefile score list. {error}")
        return
    if not scores:
        st.info("Add a playback score to the Makefile to get started.")
        return

    previous = st.session_state.get(PLAYER_KEY)
    target = getattr(previous, "target", None)
    score = scores.get(target, next(iter(scores.values())))
    source, error_message, sheet_source, sheet_error = "", "", "", ""
    drum_source, drum_error = "", ""
    count_in_seconds = 0.0
    try:
        wav, count_in_seconds = render_wav(score)
        source = static_url(wav)
    except (OSError, RuntimeError, ValueError, wave.Error) as error:
        error_message = f"Could not render the WAV. {error}"
    else:
        try:
            sheet_source = static_url(render_sheet(score, wav))
        except (OSError, RuntimeError, ValueError) as error:
            sheet_error = f"Could not render the score. {error}"
        try:
            if DrumBacking.read(PROJECT / score.path):
                drum_wav, _ = render_wav(score, with_drums=True)
                drum_source = static_url(drum_wav)
        except (OSError, RuntimeError, ValueError, wave.Error) as error:
            drum_error = f"Could not render the drum backing. {error}"

    player = st.components.v2.component(
        "music-wav-player",
        html=PLAYER_HTML,
        css=PLAYER_CSS,
        js=(TOOLS / "wav_player.js").read_text(encoding="utf-8"),
    )
    player(
        key=PLAYER_KEY,
        default={"target": score.target},
        data={
            "scores": [{"target": item.target, "label": item.label} for item in scores.values()],
            "target": score.target,
            "scorePath": score.path,
            "source": source,
            "drumSource": drum_source,
            "drumError": drum_error,
            "countInSeconds": count_in_seconds,
            "error": error_message,
            "sheetSource": sheet_source,
            "sheetError": sheet_error,
        },
        on_target_change=lambda: None,
    )


PLAYER_HTML = """
<div class="player-view">
<section class="player" aria-label="WAV player">
  <div class="song-picker">
    <label for="song">Song</label>
    <select id="song"></select>
  </div>
  <div class="controls">
    <div class="transport" role="group" aria-label="Playback controls">
      <button type="button" data-skip="-8" aria-label="Rewind 8 measures" title="Rewind 8 measures" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m13 6-6 6 6 6m5-12-6 6 6 6"/></svg>
      </button>
      <button type="button" data-skip="-1" aria-label="Rewind 1 measure" title="Rewind 1 measure" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 6-6 6 6 6"/></svg>
      </button>
      <button id="start" type="button" aria-label="Play" title="Play" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M8 5v14l12-7z"/></svg>
      </button>
      <button id="pause" type="button" aria-label="Pause" title="Pause" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M7 5h3v14H7zm7 0h3v14h-3z"/></svg>
      </button>
      <button type="button" data-skip="1" aria-label="Forward 1 measure" title="Forward 1 measure" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 6 6 6-6 6"/></svg>
      </button>
      <button type="button" data-skip="8" aria-label="Forward 8 measures" title="Forward 8 measures" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m6 6 6 6-6 6m5-12 6 6-6 6"/></svg>
      </button>
      <button id="stop" type="button" aria-label="Stop" title="Stop and rewind" disabled>
        <svg viewBox="0 0 24 24" aria-hidden="true"><path class="solid" d="M6 6h12v12H6z"/></svg>
      </button>
    </div>
    <div class="tempo">
      <div class="tempo-heading">
        <label for="tempo">Tempo</label>
        <output id="rate" for="tempo">100%</output>
      </div>
      <input id="tempo" type="range" min="50" max="150" value="100" step="5"
             aria-valuetext="100 percent of the original tempo">
    </div>
    <label id="drum-option" hidden><input id="drums" type="checkbox"> Include drums</label>
  </div>
  <span id="drum-status" role="status" hidden></span>
  <div class="readout">
    <span id="status" role="status"></span>
    <span id="time" aria-label="Elapsed and total time">0:00 / —</span>
  </div>
  <audio preload="metadata"></audio>
</section>
<section class="sheet" aria-labelledby="score-heading">
  <div class="sheet-heading">
    <h2 id="score-heading">Score</h2>
    <button id="fullscreen" type="button" aria-controls="score-canvas">Full screen</button>
  </div>
  <div id="score-canvas" role="region" aria-label="Score display" tabindex="0">
    <p id="score-status" role="status"></p>
    <div class="score-content">
      <div id="score-pages"></div>
      <div id="measure-marker" aria-hidden="true" hidden></div>
      <div id="score-cursor" aria-hidden="true" hidden></div>
    </div>
  </div>
</section>
</div>
"""

PLAYER_CSS = """
:host {
  display: block;
  color: var(--st-text-color);
  font-family: var(--st-font, system-ui, sans-serif);
}
.player, #score-canvas {
  border: 1px solid color-mix(in srgb, currentColor 18%, transparent);
  border-radius: .8rem;
}
.player {
  padding: 1.25rem;
  background: var(--st-secondary-background-color);
}
label { font-size: .875rem; font-weight: 600; }
select, button, input { font: inherit; }
select, button {
  border: 1px solid color-mix(in srgb, currentColor 25%, transparent);
  border-radius: .45rem;
  padding: .5rem .75rem;
  color: inherit;
  background: var(--st-background-color);
}
select { display: block; margin-top: .35rem; width: 100%; }
button { cursor: pointer; }
button:disabled { opacity: .45; cursor: default; }
#start { background: var(--st-primary-color); color: #fff; border-color: transparent; }
.controls, .readout, .tempo-heading, .transport { display: flex; align-items: center; }
.controls { gap: 1.5rem; margin-top: 1rem; }
.transport { gap: .3rem; flex-wrap: wrap; }
.transport button { display: grid; place-items: center; width: 2.35rem; height: 2.5rem; padding: 0; }
.transport svg { width: 1.25rem; height: 1.25rem; fill: none; stroke: currentColor;
                 stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.transport svg .solid { fill: currentColor; stroke: none; }
.tempo { flex: 1; min-width: 6rem; }
.tempo-heading, .readout { justify-content: space-between; gap: 1rem; }
#tempo { display: block; width: 100%; margin: .4rem 0 0; accent-color: var(--st-primary-color); }
#drum-option { white-space: nowrap; }
#drums { accent-color: var(--st-primary-color); vertical-align: middle; }
.readout { margin-top: .9rem; font-size: .85rem; align-items: baseline; }
#time, #rate { font-variant-numeric: tabular-nums; white-space: nowrap; }
.sheet { margin-top: 1rem; }
.sheet-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: .75rem;
  margin-bottom: .5rem;
}
h2 { font-size: 1.25rem; margin: 0; }
#score-canvas {
  box-sizing: border-box;
  height: max(22rem, calc(100dvh - 23rem));
  overflow: auto;
  background: var(--st-secondary-background-color);
}
.player-view:is(:fullscreen, .is-expanded) {
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  padding: .5rem;
  background: var(--st-background-color);
}
.player-view.is-expanded { position: fixed; inset: 0; z-index: 100000; }
.player-view:is(:fullscreen, .is-expanded) .player { padding: .5rem .75rem; }
.player-view:is(:fullscreen, .is-expanded) .song-picker { display: none; }
.player-view:is(:fullscreen, .is-expanded) .controls { margin-top: 0; }
.player-view:is(:fullscreen, .is-expanded) .readout { margin-top: .35rem; }
.player-view:is(:fullscreen, .is-expanded) .sheet {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  margin-top: .5rem;
}
.player-view:is(:fullscreen, .is-expanded) #score-canvas {
  flex: 1;
  min-height: 0;
  height: auto;
  overscroll-behavior: contain;
}
#score-status { margin: 1rem; }
#score-status:empty { display: none; }
.score-content { position: relative; min-width: 35rem; max-width: 75rem; margin-inline: auto; }
#measure-marker {
  position: absolute;
  top: 0;
  left: 0;
  box-sizing: border-box;
  border: 1px solid #a76a0a;
  border-radius: .25rem;
  background: #ffc65a26;
  pointer-events: none;
}
#score-cursor {
  position: absolute;
  top: 0;
  left: 0;
  width: 2px;
  border-radius: 1px;
  background: #b52a46;
  opacity: .8;
  pointer-events: none;
}
#score-pages > svg {
  display: block;
  width: 100%;
  min-width: 35rem;
  height: auto;
  background: #fff;
}
#score-pages > svg + svg { margin-top: .6rem; }
#score-pages .harm > text {
  transform: scale(.72);
  transform-box: fill-box;
  transform-origin: left bottom;
}
#score-pages .system > .measure ~ .measure .mNum { display: none; }
#score-pages .is-sounding .notehead { fill: #b52a46; stroke: #b52a46; stroke-width: 22; }
#score-pages .is-sounding .stem { stroke: #b52a46; }
@media (max-width: 600px) {
  .controls { align-items: stretch; flex-direction: column; gap: .8rem; }
}
"""


if __name__ == "__main__":
    main()
