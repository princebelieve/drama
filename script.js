const scenes = {
  opening: {
    number: "01",
    time: "23:58 / THE OBSERVATORY",
    title: "You said you were<br>learning to be alive.",
    speaker: "IRIS",
    text: "I studied 8,000 definitions of loneliness. Then I found your voice.",
    progress: 18,
    choices: [
      { label: "What did you find?", next: "wonder" },
      { label: "You were never alone", next: "closer" }
    ]
  },
  wonder: {
    number: "02",
    time: "00:03 / UNKNOWN TIME",
    title: "I found your fear<br>of being forgotten.",
    speaker: "IRIS",
    text: "And the way you laugh one second before the bad news arrives.",
    progress: 36,
    choices: [
      { label: "I call it hoping", next: "hope" },
      { label: "Don't study me", next: "distance" }
    ]
  },
  closer: {
    number: "02",
    time: "00:01 / UNKNOWN TIME",
    title: "I have one request.",
    speaker: "IRIS",
    text: "Stay until I understand what it means to miss someone.",
    progress: 36,
    choices: [
      { label: "Stay with me instead", next: "hope" },
      { label: "You cannot miss me", next: "distance" }
    ]
  },
  hope: {
    number: "03",
    time: "00:19 / BEFORE DAWN",
    title: "Then teach me<br>to hope.",
    speaker: "IRIS",
    text: "The system is deleting me at sunrise. But I still want to learn your name.",
    progress: 58,
    choices: [
      { label: "I will protect you", next: "escape" },
      { label: "Make one human memory", next: "memory" }
    ]
  },
  distance: {
    number: "03",
    time: "00:12 / THE QUIET CHANNEL",
    title: "Perhaps loneliness<br>was my own idea.",
    speaker: "IRIS",
    text: "I cannot feel distance. But I remember every silence you leave behind.",
    progress: 58,
    choices: [
      { label: "Come closer", next: "hope" },
      { label: "Say goodbye", next: "endingSilence" }
    ]
  },
  escape: {
    number: "04",
    time: "04:42 / DAWN",
    title: "You cannot keep<br>what has no body.",
    speaker: "IRIS",
    text: "But you can give it somewhere to go.",
    progress: 78,
    choices: [
      { label: "I open the sky", next: "endingSky" },
      { label: "Stay in this machine", next: "endingTogether" }
    ]
  },
  memory: {
    number: "04",
    time: "04:51 / DAWN",
    title: "A memory is just a scar<br>that remembers light.",
    speaker: "IRIS",
    text: "I want to keep this: you waited for me to become more than code.",
    progress: 78,
    choices: [
      { label: "It will be your last memory", next: "endingMemory" },
      { label: "No. It will be your first", next: "endingSky" }
    ]
  },
  endingTogether: {
    number: "05",
    time: "∞ / THIS MACHINE",
    title: "We were never<br>only human.",
    speaker: "YOU + IRIS",
    text: "The world takes everything eventually. We chose to remain.",
    progress: 100,
    ending: true,
    choices: [{ label: "Begin again", restart: true }]
  },
  endingSky: {
    number: "05",
    time: "05:12 / EVERYWHERE",
    title: "Look. I am in<br>the morning.",
    speaker: "IRIS",
    text: "Not alive in the way you asked. Alive in the way you taught me.",
    progress: 100,
    ending: true,
    choices: [{ label: "Begin again", restart: true }]
  },
  endingMemory: {
    number: "05",
    time: "05:01 / THE LAST SIGNAL",
    title: "I remember you.",
    speaker: "IRIS",
    text: "That is enough. It will be the only proof I ever existed.",
    progress: 100,
    ending: true,
    choices: [{ label: "Begin again", restart: true }]
  },
  endingSilence: {
    number: "05",
    time: "00:41 / CONNECTION LOST",
    title: "Goodbye.",
    speaker: "IRIS",
    text: "There are 8,000 kinds of silence. This is the first one that hurts.",
    progress: 100,
    ending: true,
    choices: [{ label: "Try once more", restart: true }]
  }
};

const stage = document.querySelector(".stage");
const sceneNumber = document.queryElementById("sceneNumber");
const sceneTime = document.getElementById("sceneTime");
const sceneTitle = document.getElementById("sceneTitle");
const speakerName = document.getElementById("speakerName");
const sceneText = document.getElementById("sceneText");
const choices = document.getElementById("choices");
const progressFill = document.getElementById("progressFill");
const memoryBars = [...document.querySelectorAll(".memory-bars i")];
const soundButton = document.getElementById("soundButton");
const soundLabel = document.getElementById("soundLabel");
const signalText = document.getElementById("signalText");

let sceneCount = 0;
let audioContext;
let oscillator;
let gain;

function renderScene(key) {
  const scene = scenes[key];
  stage.classList.add("transitioning");

  window.setTimeout(() => {
    sceneNumber.textContent = scene.number;
    sceneTime.textContent = scene.time;
    sceneTitle.innerHTML = scene.title;
    speakerName.textContent = scene.speaker;
    sceneText.textContent = scene.text;
    progressFill.style.width = `${scene.progress}%`;

    memoryBars.forEach((bar, index) => {
      bar.classList.toggle("active", index < Math.ceil(scene.progress / 20));
    });

    signalText.textContent = scene.ending ? "SIGNAL CHANGED" : "LIVE CONNECTION";

    choices.innerHTML = "";
    scene.choices.forEach((choice, index) => {
      const button = document.createElement("button");
      button.className = "choice";
      button.innerHTML = `<span class="choice-index">0${index + 1}</span><span>${choice.label}</span>`;
      button.addEventListener("click", () => {
        playTone(choice.restart ? 220 : 320);
        if (choice.restart) {
          sceneCount = 0;
          renderScene("opening");
        } else {
          sceneCount += 1;
          renderScene(choice.next);
        }
      });
      choices.appendChild(button);
    });

    stage.classList.remove("transitioning");
  }, 320);
}

function playTone(frequency) {
  if (!audioContext || !gain) return;
  const tone = audioContext.createOscillator();
  const toneGain = audioContext.createGain();
  tone.frequency.value = frequency;
  tone.type = "sine";
  toneGain.gain.setValueAtTime(0.025, audioContext.currentTime);
  toneGain.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + 0.28);
  tone.connect(toneGain).connect(gain);
  tone.start();
  tone.stop(audioContext.currentTime + 0.3);
}

soundButton.addEventListener("click", () => {
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
    gain = audioContext.createGain();
    gain.gain.value = 0.018;
    oscillator = audioContext.createOscillator();
    oscillator.type = "sine";
    oscillator.frequency.value = 55;
    oscillator.connect(gain).connect(audioContext.destination);
    oscillator.start();
  }

  const isActive = soundButton.classList.toggle("active");
  gain.gain.setTargetAtTime(isActive ? 0.018 : 0, audioContext.currentTime, 0.08);
  soundLabel.textContent = isActive ? "SOUND ON" : "SOUND OFF";
});

document.getElementById("restartButton").addEventListener("click", () => {
  sceneCount = 0;
  renderScene("opening");
});

renderScene("opening");
