// Compare saved outcomes for the corrected and one-digit controls.
// The browser illustrates the edit. It does not run the grader.
const choice = document.getElementById("choice");
const result = document.getElementById("result");
const explanation = document.getElementById("explain");
choice.hidden = false;
for (const button of choice.children) {
  button.addEventListener("click", () => {
    for (const option of choice.children) {
      option.setAttribute("aria-pressed", String(option === button));
    }
    const corrected = button.dataset.value === "0";
    result.textContent = corrected ? "13/13" : "12/13";
    explanation.textContent = corrected
      ? "Label 0 means the root is lowest. The bass is C♯, the root."
      : "Label 1 means E is lowest. The bass is actually C♯.";
  });
}

// Synthesize the four recorded opening pitches, including the doubled E.
// Changing the label never changes the audio.
const play = document.getElementById("play");
let audio;
if (window.AudioContext) play.hidden = false;
play.addEventListener("click", async () => {
  play.disabled = true;
  try {
    audio ??= new AudioContext();
    await audio.resume();
    const now = audio.currentTime;
    for (const midi of [49, 64, 64, 68]) {
      const tone = audio.createOscillator();
      const gain = audio.createGain();
      tone.type = "triangle";
      tone.frequency.value = 440 * 2 ** ((midi - 69) / 12);
      gain.gain.setValueAtTime(0, now);
      gain.gain.linearRampToValueAtTime(0.085, now + 0.025);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + 1.7);
      tone.connect(gain).connect(audio.destination);
      tone.start(now);
      tone.stop(now + 1.72);
    }
    play.querySelector("span").textContent = "Playing…";
    setTimeout(() => {
      play.disabled = false;
      play.querySelector("span").textContent = "Play chord";
    }, 1700);
  } catch {
    play.querySelector("span").textContent = "Audio unavailable";
  }
});
