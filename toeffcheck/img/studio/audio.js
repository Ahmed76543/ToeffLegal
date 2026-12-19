// Kurze, lokal synthetisierte Klänge. Ein Audiokontext entsteht erst beim Einschalten.
const RATE = 32000;
const TAU = Math.PI * 2;
const { sin, exp } = Math;
let session;

function makeSound(ctx, name) {
  const spec = sounds.get(name);
  const buffer = ctx.createBuffer(name === 'move' ? 2 : 1, Math.ceil(spec.duration * RATE), RATE);
  const left = buffer.getChannelData(0);
  const right = name === 'move' ? buffer.getChannelData(1) : null;
  let phase = 0, noise = 0, low = 0, seed = 905;

  for (let i = 0; i < left.length; i++) {
    const t = i / RATE;
    const u = i / left.length;
    seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
    noise += 0.41 * (seed / 2147483648 - noise);
    low += 0.074 * (noise - low);
    // Sanfte Ränder vermeiden Knackser beim Start und am Clipende.
    const fade = Math.min(1, t * 800, (spec.duration - t) * 80);

    if (name === 'on') {
      // Kurzer Gasstoss. Drei Zündimpulse in zwei Umdrehungen eines Viertakters.
      // Eigene Klangskizze, keine Aufnahme eines bestimmten Motors oder Auspuffs.
      const rise = Math.min(1, Math.max(0, (t - 0.07) / 0.31));
      const rpm = 1320 + 2450 * rise * rise * (3 - 2 * rise) * exp(-3.7 * Math.max(0, t - 0.38));
      phase += TAU * rpm / (40 * RATE) * (1 + 0.014 * sin(53 * t) + 0.03 * low);
      const pulse = sin(phase);
      const body = 0.68 * pulse + 0.51 * sin(2 * phase - 0.6) + 0.29 * sin(3 * phase + 0.5)
        + 0.16 * sin(5 * phase) + 0.09 * sin(7 * phase + 0.7);
      const air = (0.22 + 0.2 * pulse) * (low * 2 + noise * 0.32);
      const level = (1 - exp(-40 * t)) * (0.5 + 0.5 * rise) * Math.min(1, (1 - u) * 2.2);
      left[i] = fade * (0.104 * level * Math.tanh(body + air) + 0.06 * noise * exp(-60 * t));
    } else if (name === 'move') {
      // Leise Luftbewegung mit leichtem Wechsel der Stereoposition.
      phase += TAU * (150 - 86 * u) / RATE;
      const sweep = sin(Math.PI * u);
      const air = fade * sweep * sweep * (0.075 * low + 0.014 * noise + 0.01 * sin(phase));
      const pan = 0.45 + 0.67 * u;
      left[i] = air * Math.cos(pan);
      right[i] = air * sin(pan);
    } else {
      const snap = (noise - low) * 0.08 * exp(-215 * t) + 0.035 * sin(TAU * 288 * t) * exp(-95 * t);
      let value = snap;
      for (const [hz, delay, decay, gain] of spec.tones) {
        const age = t - delay;
        if (age > 0) {
          value += gain * Math.min(1, age * 440) * exp(-age * decay)
            * (sin(TAU * hz * age) + 0.22 * sin(TAU * hz * 2.72 * age));
        }
      }
      left[i] = fade * value;
    }
  }
  return buffer;
}

// Dauer und Sperrzeit in Sekunden. Pro Teilton Frequenz, Einsatz, Dämpfung, Pegel.
const sounds = new Map([
  ['on',     { duration: 1.18, gap: 1.2 }],
  ['move',   { duration: 0.38, gap: 0.32 }],
  ['turn',   { duration: 0.06, gap: 0.12, tones: [[1140, 0, 96, 0.014]] }],
  ['open',   { duration: 0.16, gap: 0.12, tones: [[247, 0, 32, 0.039], [740, 0.019, 43, 0.018]] }],
  ['add',    { duration: 0.28, gap: 0.07, tones: [[740, 0, 28, 0.036], [1109, 0.044, 21, 0.028]] }],
  ['remove', { duration: 0.22, gap: 0.07, tones: [[740, 0, 32, 0.026], [494, 0.036, 25, 0.031]] }],
]);

function silence() {
  const active = session;
  session = undefined;
  if (!active) return;
  for (const source of active.playing) source.disconnect();
  active.playing.clear();
  active.bank.clear();
  if (active.ctx.state !== 'closed') active.ctx.close().catch(() => {});
}

export async function setSound(on) {
  if (!on) {
    silence();
    return false;
  }
  const Audio = globalThis.AudioContext || globalThis.webkitAudioContext;
  if (!Audio) return false;
  let current = session;
  try {
    if (!current || current.ctx.state === 'closed') {
      const ctx = new Audio({ latencyHint: 'interactive' });
      current = session = { ctx, bank: new Map(), playing: new Set(), last: new Map() };
    }
    if (current.ctx.state !== 'running') await current.ctx.resume();
    if (session === current && current.ctx.state === 'running') return true;
  } catch {
    // Die Bedienung bleibt auch ohne verfügbares Audiogerät möglich.
  }
  if (current === session) silence();
  return false;
}

export function cue(name) {
  const active = session;
  const spec = sounds.get(name);
  if (!spec || !active || active.ctx.state !== 'running' || globalThis.document?.hidden) return;
  const { ctx, last, bank, playing } = active;
  if (playing.size >= 6 || ctx.currentTime - (last.get(name) ?? -Infinity) < spec.gap) return;
  last.set(name, ctx.currentTime);
  if (!bank.has(name)) bank.set(name, makeSound(ctx, name));
  const source = ctx.createBufferSource();
  source.buffer = bank.get(name);
  source.connect(ctx.destination);
  source.onended = () => {
    source.disconnect();
    playing.delete(source);
  };
  playing.add(source);
  source.start();
}
