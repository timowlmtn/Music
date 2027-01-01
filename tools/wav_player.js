function registerMusicFonts(svg) {
  // Embedded SVG styles cannot register fonts from inside the player's shadow DOM.
  const faces = /@font-face\s*\{\s*font-family:\s*'([^']+)';\s*src:\s*url\((data:font\/woff2;base64,[A-Za-z0-9+/=]+)\)/g;
  for (const style of svg.querySelectorAll("style")) {
    for (const [, family, source] of style.textContent.matchAll(faces)) {
      if (![...document.fonts].some(font => font.family === family)) {
        document.fonts.add(new FontFace(family, `url(${source})`));
      }
    }
  }
}

export default function mountPlayer({ parentElement, data, setStateValue }) {
  const song = parentElement.querySelector("#song");
  const start = parentElement.querySelector("#start");
  const pause = parentElement.querySelector("#pause");
  const stop = parentElement.querySelector("#stop");
  const skipButtons = parentElement.querySelectorAll("[data-skip]");
  const tempo = parentElement.querySelector("#tempo");
  const drums = parentElement.querySelector("#drums");
  const drumOption = parentElement.querySelector("#drum-option");
  const drumStatus = parentElement.querySelector("#drum-status");
  const rate = parentElement.querySelector("#rate");
  const time = parentElement.querySelector("#time");
  const status = parentElement.querySelector("#status");
  const audio = parentElement.querySelector("audio");
  const cleanupKey = Symbol.for("music.wavPlayer.cleanup");
  audio[cleanupKey]?.();
  const playerView = parentElement.querySelector(".player-view");
  const fullscreen = parentElement.querySelector("#fullscreen");
  const canvas = parentElement.querySelector("#score-canvas");
  const sheet = parentElement.querySelector("#score-pages");
  const marker = parentElement.querySelector("#measure-marker");
  const cursor = parentElement.querySelector("#score-cursor");
  const sheetStatus = parentElement.querySelector("#score-status");
  const events = new AbortController();
  const listener = { signal: events.signal };
  let frames = [];
  let measures = [];
  let cueIndex = -1;
  let frameIndex = -1;
  let activeNotes = [];
  let currentSystem;
  let cursorMeasure;
  let cursorAnchor;
  let animation;
  let audioSwap;
  let stopped = audio.paused && audio.currentTime === 0;

  song.replaceChildren(...data.scores.map(
    ({ target, label }) => new Option(label, target),
  ));
  song.value = data.target;
  song.disabled = false;
  canvas.dataset.score = data.scorePath;
  audio.preservesPitch = true;
  drumOption.hidden = !data.drumSource;
  drumStatus.textContent = data.drumError;
  drumStatus.hidden = !data.drumError;
  drums.checked = Boolean(data.drumSource) && audio.getAttribute("src") === data.drumSource;

  function showFullscreenControl() {
    const expanded = parentElement.fullscreenElement === playerView || playerView.classList.contains("is-expanded");
    fullscreen.textContent = expanded ? "Exit full screen" : "Full screen";
  }

  fullscreen.addEventListener("click", async () => {
    if (parentElement.fullscreenElement === playerView) {
      await document.exitFullscreen();
    } else if (playerView.classList.contains("is-expanded")) {
      playerView.classList.remove("is-expanded");
    } else if (document.fullscreenEnabled && playerView.requestFullscreen) {
      try {
        await playerView.requestFullscreen();
      } catch {
        if (!events.signal.aborted) playerView.classList.add("is-expanded");
      }
    } else {
      playerView.classList.add("is-expanded");
    }
    showFullscreenControl();
  }, listener);
  document.addEventListener("fullscreenchange", showFullscreenControl, listener);
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape" || !playerView.classList.contains("is-expanded")) return;
    playerView.classList.remove("is-expanded");
    showFullscreenControl();
    fullscreen.focus({ preventScroll: true });
  }, listener);
  showFullscreenControl();

  function showTempo() {
    const percent = Number(tempo.value);
    audio.playbackRate = percent / 100;
    rate.value = `${percent}%`;
    tempo.setAttribute("aria-valuetext", `${percent} percent of the original tempo`);
  }

  function stopAudio() {
    stopped = true;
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
    clearMeasureCue();
    currentSystem = undefined;
    cursorMeasure = undefined;
    cursorAnchor = undefined;
    cursor.hidden = true;
    canvas.scrollTop = 0;
    canvas.scrollLeft = 0;
  }

  function clearMeasureCue() {
    cueIndex = -1;
    marker.hidden = true;
    delete marker.dataset.measure;
  }

  function positionMeasureCue() {
    if (cueIndex < 0) return;
    const [, measureId] = measures[cueIndex];
    const measure = parentElement.getElementById(measureId);
    if (!measure) return;
    const bounds = measure.getBoundingClientRect();
    const origin = sheet.getBoundingClientRect();
    marker.style.transform = `translate(${bounds.left - origin.left}px, ${bounds.top - origin.top}px)`;
    marker.style.width = `${bounds.width}px`;
    marker.style.height = `${bounds.height}px`;
    marker.dataset.measure = measureId;
    marker.hidden = false;
  }

  function waitingForCue() {
    return cueIndex >= 0 && audio.currentTime - data.countInSeconds < measures[cueIndex][0];
  }

  function cuedMeasureNumber() {
    return measures[cueIndex][3] ?? cueIndex + 1;
  }

  function indexAt(events, seconds) {
    let first = 0;
    let last = events.length;
    while (first < last) {
      const middle = Math.floor((first + last) / 2);
      if (events[middle][0] <= seconds + 0.00001) first = middle + 1;
      else last = middle;
    }
    return first - 1;
  }

  function positionCursor(measure) {
    const system = measure?.closest(".system");
    if (!system) {
      cursor.hidden = true;
      return;
    }
    let latestHead;
    let rightmost = -Infinity;
    for (const note of activeNotes) {
      if (note.closest(".measure") !== measure) continue;
      const head = note.querySelector(".notehead");
      if (!head) continue;
      const x = head.getBoundingClientRect().left;
      if (x > rightmost) {
        latestHead = head;
        rightmost = x;
      }
    }
    if (latestHead || cursorMeasure !== measure) {
      cursorAnchor = latestHead || measure;
      cursorMeasure = measure;
    }

    const scoreBounds = sheet.getBoundingClientRect();
    const systemBounds = system.getBoundingClientRect();
    const anchor = cursorAnchor.getBoundingClientRect();
    const x = anchor.left + (cursorAnchor === measure ? 5 : anchor.width / 2);
    cursor.style.transform = `translate(${x - scoreBounds.left}px, ${systemBounds.top - scoreBounds.top}px)`;
    cursor.style.height = `${systemBounds.height}px`;
    cursor.hidden = false;

    const view = canvas.getBoundingClientRect();
    if (system !== currentSystem) {
      currentSystem = system;
      let top = systemBounds.top;
      let bottom = systemBounds.bottom;
      if (!marker.hidden) {
        const cueBounds = marker.getBoundingClientRect();
        const bothTop = Math.min(top, cueBounds.top);
        const bothBottom = Math.max(bottom, cueBounds.bottom);
        if (bothBottom - bothTop < view.height - 24) {
          top = bothTop;
          bottom = bothBottom;
        }
      }
      if (top < view.top || bottom > view.bottom) {
        canvas.scrollTop += top - view.top - 12;
      }
    }
    if (x < view.left + 12 || x > view.right - 12) {
      canvas.scrollLeft += x - view.left - 24;
    }
  }

  function updateScore(force = false) {
    const musicTime = audio.currentTime - data.countInSeconds;
    if (cueIndex >= 0 && measures[cueIndex + 1]?.[0] <= musicTime) clearMeasureCue();
    if (force) positionMeasureCue();
    if (stopped || musicTime < 0 || !frames.length) return;
    const nextFrame = indexAt(frames, musicTime);
    if (nextFrame < 0 || (!force && nextFrame === frameIndex)) return;

    clearHighlight();
    frameIndex = nextFrame;
    const [, measure, noteIds] = frames[frameIndex];
    activeNotes = noteIds.map(id => parentElement.getElementById(id)).filter(Boolean);
    for (const note of activeNotes) note.classList.add("is-sounding");
    positionCursor(parentElement.getElementById(measure));
  }

  function animateScore() {
    if (audio.paused || audio.ended) return;
    const count = audio.currentTime < data.countInSeconds
      ? Math.floor(4 * audio.currentTime / data.countInSeconds) + 1
      : null;
    const message = count !== null ? `Count-in · ${count}`
      : waitingForCue() ? `Pickup to measure ${cuedMeasureNumber()}` : "Playing";
    if (status.textContent !== message) status.textContent = message;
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
        registerMusicFonts(svg);
        return document.importNode(svg, true);
      }));
      frames = score.frames;
      measures = score.measures;
      sheetStatus.textContent = "";
      showControls();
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
    if (audioSwap) return;
    const elapsed = Math.max(0, audio.currentTime - data.countInSeconds);
    const duration = audio.duration - data.countInSeconds;
    time.textContent = `${formatTime(elapsed)} / ${formatTime(duration)}`;
  }

  function showControls() {
    const loaded = !audioSwap && Boolean(audio.getAttribute("src")) && audio.readyState > 0 && !audio.error;
    start.disabled = !loaded || !audio.paused;
    pause.disabled = !loaded || audio.paused;
    stop.disabled = !loaded || (audio.paused && audio.currentTime === 0);
    drums.disabled = !data.drumSource || Boolean(audioSwap) || song.disabled;
    for (const button of skipButtons) button.disabled = !loaded || !measures.length;
  }

  function skipMeasures(step) {
    if (!measures.length) return;
    const current = Math.max(0, indexAt(measures, audio.currentTime - data.countInSeconds));
    const reference = waitingForCue() ? cueIndex : current;
    cueIndex = Math.max(0, Math.min(measures.length - 1, reference + step));
    stopped = false;
    currentSystem = undefined;
    cursorMeasure = undefined;
    const [, , pickup] = measures[cueIndex];
    if (pickup === null) {
      clearHighlight();
      cursor.hidden = true;
      canvas.scrollTop = 0;
      canvas.scrollLeft = 0;
    }
    audio.currentTime = pickup === null ? 0 : data.countInSeconds + pickup;
    if (audio.paused) status.textContent = `Cue for measure ${cuedMeasureNumber()}`;
    updateScore(true);
    showTime();
    showControls();
  }

  song.addEventListener("change", () => {
    audioSwap = undefined;
    stopAudio();
    audio.removeAttribute("src");
    audio.load();
    measures = [];
    tempo.value = "100";
    showTempo();
    song.disabled = true;
    showControls();
    showTime();
    status.textContent = "Preparing WAV…";
    frames = [];
    sheet.replaceChildren();
    sheetStatus.textContent = "Preparing score…";
    setStateValue("target", song.value);
  }, listener);
  drums.addEventListener("change", () => {
    audioSwap = { position: audio.currentTime, resume: !audio.paused && !audio.ended };
    audio.pause();
    audio.setAttribute("src", drums.checked ? data.drumSource : data.source);
    audio.load();
    status.textContent = "Loading WAV…";
    showControls();
  }, listener);
  start.addEventListener("click", async () => {
    try {
      if (audio.ended) stopAudio();
      await audio.play();
    } catch {
      if (!song.disabled) status.textContent = "Playback could not start.";
    }
  }, listener);
  pause.addEventListener("click", () => audio.pause(), listener);
  for (const button of skipButtons) {
    button.addEventListener("click", () => skipMeasures(Number(button.dataset.skip)), listener);
  }
  stop.addEventListener("click", () => {
    stopAudio();
    status.textContent = "Stopped";
    showControls();
    showTime();
  }, listener);
  tempo.addEventListener("input", showTempo, listener);
  audio.addEventListener("loadedmetadata", () => {
    const previous = audioSwap;
    audioSwap = undefined;
    if (previous) audio.currentTime = Math.min(previous.position, audio.duration);
    showTempo();
    status.textContent = previous && !stopped ? "Paused" : "Ready";
    showControls();
    showTime();
    if (previous?.resume) {
      audio.play().catch(() => {
        if (!events.signal.aborted && !song.disabled) status.textContent = "Press Play to resume.";
      });
    }
  }, listener);
  audio.addEventListener("play", () => {
    stopped = false;
    showControls();
    cancelAnimationFrame(animation);
    animateScore();
  }, listener);
  audio.addEventListener("timeupdate", showTime, listener);
  audio.addEventListener("pause", () => {
    cancelAnimationFrame(animation);
    if (!audioSwap && !stopped && !audio.ended) {
      status.textContent = waitingForCue() ? `Cue for measure ${cuedMeasureNumber()}` : "Paused";
      updateScore(true);
    }
    showControls();
  }, listener);
  audio.addEventListener("seeked", () => {
    if (!audioSwap) updateScore(true);
  }, listener);
  audio.addEventListener("ended", () => {
    status.textContent = "Finished";
    clearHighlight();
    showControls();
  }, listener);
  audio.addEventListener("error", () => {
    audioSwap = undefined;
    if (audio.getAttribute("src")) status.textContent = "The WAV could not be loaded.";
    showControls();
  }, listener);

  const source = drums.checked ? data.drumSource : data.source;
  if (audio.getAttribute("src") !== (source || null)) {
    stopAudio();
    if (source) audio.setAttribute("src", source);
    else audio.removeAttribute("src");
    audio.load();
  }
  status.textContent = data.error || (audio.readyState > 0 ? "Ready" : "Loading WAV…");
  showTempo();
  showControls();
  showTime();
  loadScore();
  const resize = new ResizeObserver(() => {
    currentSystem = undefined;
    updateScore(true);
  });
  resize.observe(canvas);
  function cleanup() {
    if (audio[cleanupKey] !== cleanup) return;
    delete audio[cleanupKey];
    events.abort();
    resize.disconnect();
    cancelAnimationFrame(animation);
    clearHighlight();
    audio.pause();
  }
  audio[cleanupKey] = cleanup;
  return cleanup;
}
