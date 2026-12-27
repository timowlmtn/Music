"""Local Streamlit player for the scores in the Music Makefile."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import shlex
import subprocess
from tempfile import TemporaryDirectory

import streamlit as st

from score_follow import write_score_manifest


TOOLS = Path(__file__).resolve().parent
PROJECT = TOOLS.parent
PLAYER_KEY = "wav_player"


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


def render_wav(score: Score) -> Path:
    digest = sha256()
    for source in (PROJECT / score.path, PROJECT / "Makefile", TOOLS / "play_midi.py"):
        digest.update(source.read_bytes())

    cache = Path(audio_cache().name)
    wav = cache / f"{score.target}-{digest.hexdigest()[:20]}.wav"
    midi = wav.with_suffix(".mid")
    if not wav.is_file() or not midi.is_file():
        with TemporaryDirectory(dir=cache) as render_dir:
            output = Path(render_dir) / "score.wav"
            midi_output = output.with_suffix(".mid")
            flags = shlex.join(
                ("--no-play", "--wav-out", str(output), "--midi-out", str(midi_output))
            ).replace("$", "$$")
            run_make(score.target, f"PLAY_FLAGS={flags}")
            midi_output.replace(midi)
            output.replace(wav)
    return wav


def render_sheet(score: Score, wav: Path) -> Path:
    manifest = wav.with_suffix(".json")
    if not manifest.is_file():
        with TemporaryDirectory(dir=wav.parent) as render_dir:
            output = Path(render_dir) / manifest.name
            write_score_manifest(PROJECT / score.path, wav.with_suffix(".mid"), output)
            output.replace(manifest)
    return manifest


def static_url(asset: Path) -> str:
    return f"app/static/{asset.parent.name}/{asset.name}"


def main() -> None:
    st.set_page_config(page_title="Music Player")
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
    try:
        wav = render_wav(score)
        source = static_url(wav)
    except (OSError, RuntimeError) as error:
        error_message = f"Could not render the WAV. {error}"
    else:
        try:
            sheet_source = static_url(render_sheet(score, wav))
        except (OSError, RuntimeError, ValueError) as error:
            sheet_error = f"Could not render the score. {error}"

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
            "error": error_message,
            "sheetSource": sheet_source,
            "sheetError": sheet_error,
        },
        on_target_change=lambda: None,
    )


PLAYER_HTML = """
<section class="player" aria-label="WAV player">
  <label for="song">Song</label>
  <select id="song"></select>
  <div class="controls">
    <div class="transport">
      <button id="start" type="button" disabled>Start</button>
      <button id="stop" type="button" disabled>Stop</button>
    </div>
    <div class="tempo">
      <div class="tempo-heading">
        <label for="tempo">Tempo</label>
        <output id="rate" for="tempo">100%</output>
      </div>
      <input id="tempo" type="range" min="50" max="150" value="100" step="5"
             aria-valuetext="100 percent of the original tempo">
    </div>
  </div>
  <div class="readout">
    <span id="status" role="status"></span>
    <span id="time" aria-label="Elapsed and total time">0:00 / —</span>
  </div>
  <audio preload="metadata"></audio>
</section>
<section class="sheet" aria-labelledby="score-heading">
  <h2 id="score-heading">Score</h2>
  <div id="score-canvas" role="region" aria-label="Score display" tabindex="0">
    <p id="score-status" role="status"></p>
    <div id="score-pages"></div>
  </div>
</section>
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
button { min-width: 4.5rem; cursor: pointer; }
button:disabled { opacity: .45; cursor: default; }
#start { background: var(--st-primary-color); color: #fff; border-color: transparent; }
.controls, .readout, .tempo-heading, .transport { display: flex; align-items: center; }
.controls { gap: 1.5rem; margin-top: 1rem; }
.transport { gap: .45rem; }
.tempo { flex: 1; min-width: 6rem; }
.tempo-heading, .readout { justify-content: space-between; gap: 1rem; }
#tempo { display: block; width: 100%; margin: .4rem 0 0; accent-color: var(--st-primary-color); }
.readout { margin-top: .9rem; font-size: .85rem; align-items: baseline; }
#time, #rate { font-variant-numeric: tabular-nums; white-space: nowrap; }
.sheet { margin-top: 1.25rem; }
h2 { font-size: 1.25rem; margin: 0 0 .55rem; }
#score-canvas {
  box-sizing: border-box;
  height: clamp(20rem, 51vh, 38rem);
  overflow: auto;
  background: var(--st-secondary-background-color);
}
#score-status { margin: 1rem; }
#score-status:empty { display: none; }
#score-pages > svg {
  display: block;
  width: 100%;
  min-width: 35rem;
  height: auto;
  background: #fff;
}
#score-pages > svg + svg { margin-top: .6rem; }
#score-pages .is-sounding .notehead { fill: #b52a46; stroke: #b52a46; stroke-width: 22; }
#score-pages .is-sounding .stem { stroke: #b52a46; }
@media (max-width: 420px) {
  .controls { align-items: stretch; flex-direction: column; gap: .8rem; }
}
"""


if __name__ == "__main__":
    main()
