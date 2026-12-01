// Synthesizes the four sound effects the template uses into public/sfx/*.wav.
// Pure math, no downloaded assets, so there is nothing to license. Seeded, so every run
// produces identical files. Run once per project: node make_sfx.mjs
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';

const DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), 'public', 'sfx');
const SR = 44100;
fs.mkdirSync(DIR, {recursive: true});

let seed = 12345;
const rnd = () => ((seed = (seed * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff);
const noise = () => rnd() * 2 - 1;

function writeWav(name, buf) {
  const N = buf.length;
  const out = Buffer.alloc(44 + N * 2);
  out.write('RIFF', 0); out.writeUInt32LE(36 + N * 2, 4); out.write('WAVE', 8);
  out.write('fmt ', 12); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20);
  out.writeUInt16LE(1, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 2, 28);
  out.writeUInt16LE(2, 32); out.writeUInt16LE(16, 34);
  out.write('data', 36); out.writeUInt32LE(N * 2, 40);
  for (let i = 0; i < N; i++) out.writeInt16LE((Math.max(-1, Math.min(1, buf[i])) * 32767) | 0, 44 + i * 2);
  fs.writeFileSync(path.join(DIR, name), out);
  console.log('  ', name, (out.length / 1024).toFixed(0) + ' KB');
}

// Transition: a soft filtered-noise sweep that swells in and out.
function whoosh() {
  const DUR = 0.55, N = (SR * DUR) | 0, b = new Float64Array(N);
  let lp = 0, prev = 0;
  for (let i = 0; i < N; i++) {
    const p = i / SR / DUR;
    const env = Math.sin(Math.PI * p) ** 1.5;
    lp += (noise() - lp) * (0.06 + 0.5 * Math.sin(Math.PI * p));
    const hp = lp - prev; prev = lp;
    b[i] = (lp * 0.7 + hp * 0.6) * env * 0.5;
  }
  writeWav('whoosh.wav', b);
}

// Something lands: a quick downward blip with a tiny click.
function pop() {
  const DUR = 0.2, N = (SR * DUR) | 0, b = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const tt = i / SR, p = tt / DUR;
    b[i] = Math.sin(2 * Math.PI * (820 - 380 * p) * tt) * Math.exp(-p * 16) * 0.5;
    if (tt < 0.006) b[i] += noise() * 0.3 * (1 - tt / 0.006);
  }
  writeWav('pop.wav', b);
}

// URL typing: soft key ticks, about 10 to 13 a second.
function typing() {
  const DUR = 1.7, N = (SR * DUR) | 0, b = new Float64Array(N);
  let tt = 0.05;
  while (tt < DUR - 0.05) {
    const s0 = (tt * SR) | 0, len = (0.03 * SR) | 0, f = 1400 + rnd() * 900;
    for (let i = 0; i < len && s0 + i < N; i++) {
      const lt = i / SR;
      b[s0 + i] += (Math.sin(2 * Math.PI * f * lt) * 0.5 + noise() * 0.5) * Math.exp(-lt * 240) * 0.28;
    }
    tt += 0.075 + rnd() * 0.06;
  }
  writeWav('typing.wav', b);
}

// The payoff: a bright C-E-G arpeggio.
function chime() {
  const DUR = 1.8, N = (SR * DUR) | 0, b = new Float64Array(N);
  [523.25, 659.25, 783.99].forEach((freq, k) => {
    for (let i = 0; i < N; i++) {
      const tt = i / SR - k * 0.09;
      if (tt < 0) continue;
      b[i] += Math.sin(2 * Math.PI * freq * tt) * Math.min(1, tt / 0.02) * Math.exp(-tt * 2.6) * 0.12;
    }
  });
  for (let i = 0; i < N; i++) b[i] = Math.tanh(b[i] * 1.3);
  writeWav('chime.wav', b);
}

console.log('Writing sound effects to', DIR);
whoosh(); pop(); typing(); chime();
