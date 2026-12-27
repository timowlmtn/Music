export default function mountPlayer({ parentElement, data, setStateValue }) {
  const song = parentElement.querySelector("#song");
  const start = parentElement.querySelector("#start");
  const stop = parentElement.querySelector("#stop");
  const tempo = parentElement.querySelector("#tempo");
  const rate = parentElement.querySelector("#rate");
  const time = parentElement.querySelector("#time");
  const status = parentElement.querySelector("#status");
  const audio = parentElement.querySelector("audio");
  const canvas = parentElement.querySelector("canvas");
  const events = new AbortController();
  const listener = { signal: events.signal };

  song.replaceChildren(...data.scores.map(
    ({ target, label }) => new Option(label, target),
  ));
  song.value = data.target;
  song.disabled = false;
  canvas.dataset.score = data.scorePath;
  audio.preservesPitch = true;

  function showTempo() {
    const percent = Number(tempo.value);
    audio.playbackRate = percent / 100;
    rate.value = `${percent}%`;
    tempo.setAttribute("aria-valuetext", `${percent} percent of the original tempo`);
  }

  function stopAudio() {
    audio.pause();
    if (audio.readyState > 0) audio.currentTime = 0;
  }

  function formatTime(seconds) {
    if (!Number.isFinite(seconds)) return "—";
    const total = Math.floor(seconds);
    return `${Math.floor(total / 60)}:${String(total % 60).padStart(2, "0")}`;
  }

  function showTime() {
    time.textContent = `${formatTime(audio.currentTime)} / ${formatTime(audio.duration)}`;
  }

  function showControls() {
    const loaded = Boolean(audio.getAttribute("src")) && !audio.error;
    start.disabled = !loaded || audio.readyState === 0 || !audio.paused;
    stop.disabled = !loaded || (audio.paused && audio.currentTime === 0);
  }

  song.addEventListener("change", () => {
    stopAudio();
    audio.removeAttribute("src");
    audio.load();
    tempo.value = "100";
    showTempo();
    showControls();
    showTime();
    song.disabled = true;
    status.textContent = "Preparing WAV…";
    setStateValue("target", song.value);
  }, listener);
  start.addEventListener("click", async () => {
    try {
      await audio.play();
    } catch {
      if (!song.disabled) status.textContent = "Playback could not start.";
    }
  }, listener);
  stop.addEventListener("click", () => {
    stopAudio();
    status.textContent = "Stopped";
    showControls();
    showTime();
  }, listener);
  tempo.addEventListener("input", showTempo, listener);
  audio.addEventListener("loadedmetadata", () => {
    status.textContent = "Ready";
    showControls();
    showTime();
  }, listener);
  audio.addEventListener("play", () => {
    status.textContent = "Playing";
    showControls();
  }, listener);
  audio.addEventListener("timeupdate", showTime, listener);
  audio.addEventListener("pause", showControls, listener);
  audio.addEventListener("ended", () => {
    status.textContent = "Finished";
    showControls();
  }, listener);
  audio.addEventListener("error", () => {
    if (audio.getAttribute("src")) status.textContent = "The WAV could not be loaded.";
    showControls();
  }, listener);

  if (audio.getAttribute("src") !== (data.source || null)) {
    stopAudio();
    if (data.source) audio.setAttribute("src", data.source);
    else audio.removeAttribute("src");
    audio.load();
  }
  status.textContent = data.error || (audio.readyState > 0 ? "Ready" : "Loading WAV…");
  showTempo();
  showControls();
  showTime();
  return () => {
    events.abort();
    audio.pause();
  };
}
