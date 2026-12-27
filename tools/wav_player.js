export default function mountPlayer({ parentElement, data, setStateValue }) {
  const song = parentElement.querySelector("#song");
  const start = parentElement.querySelector("#start");
  const stop = parentElement.querySelector("#stop");
  const tempo = parentElement.querySelector("#tempo");
  const rate = parentElement.querySelector("#rate");
  const time = parentElement.querySelector("#time");
  const status = parentElement.querySelector("#status");
  const audio = parentElement.querySelector("audio");
  const canvas = parentElement.querySelector("#score-canvas");
  const sheet = parentElement.querySelector("#score-pages");
  const sheetStatus = parentElement.querySelector("#score-status");
  const events = new AbortController();
  const listener = { signal: events.signal };
  let frames = [];
  let frameIndex = -1;
  let activeNotes = [];
  let currentSystem;
  let animation;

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
    resetScore();
  }

  function clearHighlight() {
    for (const note of activeNotes) note.classList.remove("is-sounding");
    activeNotes = [];
    frameIndex = -1;
  }

  function resetScore() {
    clearHighlight();
    currentSystem = undefined;
    canvas.scrollTop = 0;
  }

  function updateScore() {
    if (audio.paused || audio.ended || !frames.length) return;
    let first = 0;
    let last = frames.length;
    while (first < last) {
      const middle = Math.floor((first + last) / 2);
      if (frames[middle][0] <= audio.currentTime) first = middle + 1;
      else last = middle;
    }
    const nextFrame = first - 1;
    if (nextFrame < 0 || nextFrame === frameIndex) return;

    clearHighlight();
    frameIndex = nextFrame;
    const [, measure, noteIds] = frames[frameIndex];
    activeNotes = noteIds.map(id => parentElement.getElementById(id)).filter(Boolean);
    for (const note of activeNotes) note.classList.add("is-sounding");

    const system = parentElement.getElementById(measure)?.closest(".system");
    if (system && system !== currentSystem) {
      currentSystem = system;
      const view = canvas.getBoundingClientRect();
      const bounds = system.getBoundingClientRect();
      if (bounds.top < view.top || bounds.bottom > view.bottom) {
        canvas.scrollTop += bounds.top - view.top - 12;
      }
    }
  }

  function animateScore() {
    if (audio.paused || audio.ended) return;
    updateScore();
    animation = requestAnimationFrame(animateScore);
  }

  async function loadScore() {
    sheet.replaceChildren();
    sheetStatus.textContent = data.sheetError || (data.sheetSource ? "Loading score…" : "");
    if (!data.sheetSource) return;

    try {
      const response = await fetch(data.sheetSource, { signal: events.signal });
      if (!response.ok) throw new Error("The score could not be loaded.");
      const score = await response.json();
      if (events.signal.aborted || song.disabled) return;
      const parser = new DOMParser();
      sheet.replaceChildren(...score.pages.map(page => {
        const svg = parser.parseFromString(page, "image/svg+xml").documentElement;
        return document.importNode(svg, true);
      }));
      frames = score.frames;
      sheetStatus.textContent = "";
      updateScore();
    } catch {
      if (!events.signal.aborted) sheetStatus.textContent = "The score could not be loaded.";
    }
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
    frames = [];
    sheet.replaceChildren();
    sheetStatus.textContent = "Preparing score…";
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
    cancelAnimationFrame(animation);
    animateScore();
  }, listener);
  audio.addEventListener("timeupdate", showTime, listener);
  audio.addEventListener("pause", () => {
    cancelAnimationFrame(animation);
    clearHighlight();
    showControls();
  }, listener);
  audio.addEventListener("ended", () => {
    status.textContent = "Finished";
    clearHighlight();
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
  loadScore();
  return () => {
    events.abort();
    cancelAnimationFrame(animation);
    clearHighlight();
    audio.pause();
  };
}
