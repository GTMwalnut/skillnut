// Voiceover Promo Short: one Remotion component renders every Short in a series.
// Everything that differs per Short comes from src/configs/<id>.json, written by
// scripts/build_config.py from a hand-written spec plus the voiceover's word timings.
//
// Beats, in order (times are config.T, all in seconds):
//   0      kicker badge + hook title, intro browser panel types the URL and loads a real screenshot
//   s2     list panel: one row per step, chips pop in on the words that name them, counter climbs
//   s3     optional contrast card ("not a generic prompt"), a strike-through lands on T.strike
//   s4     proof panel: a real page with highlighted elements and a label chip
//   money  optional overlay over the proof: a count-up number or one big line of text
//   end    end card: URL types out, optional install command, tagline, site
import React, {createContext, useContext} from 'react';
import {
  AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig,
  interpolate, spring, Easing,
} from 'remotion';
import {loadFont as loadSans} from '@remotion/google-fonts/InterTight';
import {loadFont as loadMono} from '@remotion/google-fonts/GeistMono';

const {fontFamily: SANS} = loadSans('normal', {weights: ['600', '700', '800', '900'], subsets: ['latin']});
const {fontFamily: MONO} = loadMono('normal', {weights: ['500', '600'], subsets: ['latin']});

const FPS = 30;
const t = (s) => Math.round(s * FPS);
const CL = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'};
const EASE = Easing.bezier(0.45, 0, 0.2, 1);

// Default palette (dark, violet brand). Override any key with brand.colors in the spec.
export const DEFAULT_COLORS = {
  bg: '#0A090F', ink: '#F5F3FA', dim: '#A19BB0', accent: '#D4C7FF', onAccent: '#1B1530',
  primary: '#714CB6', glow2: '#0C4243', red: '#E5484D', green: '#2F9E6A', yellow: '#FFD60A',
  panel: '#0D1117', browserBar: '#161B22',
};
const rgba = (hex, a) => {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

const STAGE = {left: 50, top: 580, width: 980, height: 960, bar: 72};
const CONTENT_H = STAGE.height - STAGE.bar;

const Ctx = createContext(null);
const useCfg = () => useContext(Ctx).cfg;
const useC = () => useContext(Ctx).C;
export const framesFor = (cfg) => t(cfg.T.total);

// "*15* outbound skills" -> 15 in the highlight color. plain() drops the markers for sizing.
const plain = (s) => (s || '').replace(/\*/g, '');
const Marked = ({text, color}) => (
  <>{(text || '').split('*').map((s, i) => (i % 2 ? <span key={i} style={{color}}>{s}</span> : s))}</>
);
const colorOf = (C, name, fallback) => C[name] || name || fallback;

// ---------- shared pieces ----------

const Background = () => {
  const C = useC();
  const f = useCurrentFrame();
  const drift = Math.sin(f / 90) * 40;
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <AbsoluteFill style={{
        background: `radial-gradient(900px 700px at ${50 + drift / 20}% -5%, ${rgba(C.primary, 0.38)}, transparent 65%),
                     radial-gradient(700px 600px at 100% 100%, ${rgba(C.glow2, 0.35)}, transparent 70%)`,
      }} />
      <AbsoluteFill style={{
        backgroundImage: 'linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px)',
        backgroundSize: '60px 60px',
        maskImage: 'linear-gradient(to bottom, black, transparent 85%)',
        WebkitMaskImage: 'linear-gradient(to bottom, black, transparent 85%)',
      }} />
    </AbsoluteFill>
  );
};

const ProgressBar = () => {
  const C = useC();
  const f = useCurrentFrame();
  const total = framesFor(useCfg());
  return (
    <div style={{position: 'absolute', top: 0, left: 0, height: 8, width: (f / total) * 1080,
      background: `linear-gradient(90deg, ${C.primary}, ${C.accent})`}} />
  );
};

const useIn = (startS, endS) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - t(startS), fps, config: {damping: 18, stiffness: 170, mass: 0.7}});
  const out = endS == null ? 1 : interpolate(f, [t(endS) - 5, t(endS)], [1, 0], CL);
  const visible = f >= t(startS) && (endS == null || f < t(endS));
  return {s, out, visible};
};

// Title font size that keeps one line inside the 960 px title area.
const fit = (text, max = 86) => Math.min(max, Math.floor(910 / (text.length * 0.56)));

const Title = ({start, end, text, color, sub, subStart, quickOut}) => {
  const C = useC();
  const {s, out, visible} = useIn(start, end);
  const f = useCurrentFrame();
  if (!visible) return null;
  const subS = sub ? interpolate(f, [t(subStart ?? start), t(subStart ?? start) + 8], [0, 1], CL) : 0;
  const o = quickOut ? 1 : out;
  return (
    <div style={{position: 'absolute', top: 250, left: 60, right: 60, opacity: Math.min(1, s) * o,
      transform: `translateY(${(1 - Math.min(1, s)) * 40}px)`}}>
      <div style={{display: 'inline-block', background: color, color: '#fff', fontFamily: SANS, fontWeight: 900,
        fontSize: fit(plain(text)), lineHeight: 1.04, letterSpacing: -1.5, padding: '16px 28px 18px', borderRadius: 20,
        boxShadow: '0 18px 50px rgba(0,0,0,0.45)'}}><Marked text={text} color={C.yellow} /></div>
      {sub && (
        <div style={{marginTop: 22, fontFamily: SANS, fontWeight: 700, fontSize: 54, color: C.ink, letterSpacing: -0.5,
          opacity: subS, transform: `translateY(${(1 - subS) * 16}px)`}}>{sub}</div>
      )}
    </div>
  );
};

const Badge = ({start, end, children}) => {
  const {s, out, visible} = useIn(start, end);
  if (!visible) return null;
  return (
    <div style={{position: 'absolute', top: 160, left: 60, opacity: Math.min(1, s) * out,
      transform: `scale(${0.85 + 0.15 * Math.min(1, s)})`, transformOrigin: 'left center',
      display: 'flex', alignItems: 'center', gap: 14}}>{children}</div>
  );
};
const Pill = ({children}) => {
  const C = useC();
  return (
    <span style={{background: C.accent, color: C.onAccent, fontFamily: SANS, fontWeight: 900, fontSize: 32,
      padding: '6px 18px', borderRadius: 999, letterSpacing: 0.5}}>{children}</span>
  );
};
const BadgeText = ({children}) => {
  const C = useC();
  return <span style={{color: C.accent, fontFamily: SANS, fontWeight: 700, fontSize: 36}}>{children}</span>;
};

// A screenshot shown through a moving window. region = {x, y, w} in the page's CSS pixels;
// cssW is the viewport width the screenshot was captured at (scripts/capture_pages.py).
const Shot = ({src, cssW, region, children}) => {
  const C = useC();
  const scale = STAGE.width / region.w;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', background: C.panel}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: cssW * scale,
        transform: `translate(${-region.x * scale}px, ${-region.y * scale}px)`}}>
        <Img src={staticFile(src)} style={{width: '100%', display: 'block'}} />
        {children && children(scale)}
      </div>
    </div>
  );
};

const lerpRegion = (f, a, b, from, to) => {
  const p = interpolate(f, [from, to], [0, 1], {...CL, easing: EASE});
  return {x: a.x + (b.x - a.x) * p, y: a.y + (b.y - a.y) * p, w: a.w + (b.w - a.w) * p};
};

const Highlight = ({scale, box, start, color}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [t(start), t(start) + 8], [0, 1], CL);
  const pulse = 1 + 0.03 * Math.sin((f - t(start)) / 4);
  return (
    <div style={{position: 'absolute', left: (box.x - 6) * scale, top: (box.y - 5) * scale,
      width: (box.w + 12) * scale, height: (box.h + 10) * scale, border: `5px solid ${color}`,
      borderRadius: 12, opacity: p, transform: `scale(${p * pulse})`, boxShadow: `0 0 30px ${color}88`}} />
  );
};

const Lock = () => (
  <svg width="22" height="26" viewBox="0 0 22 26" style={{marginRight: 14, flexShrink: 0}}>
    <rect x="2" y="11" width="18" height="14" rx="3" fill="#7EE787" />
    <path d="M6 11V7a5 5 0 0110 0v4" stroke="#7EE787" strokeWidth="3" fill="none" />
  </svg>
);

const GitHubMark = ({size = 150, fill = '#30363D'}) => (
  <svg width={size} height={size} viewBox="0 0 16 16" fill={fill}>
    <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" />
  </svg>
);

// Shown while the intro "page" loads: the GitHub mark for github.com URLs, a ring otherwise.
const LoadingMark = ({url, size = 150}) => {
  const C = useC();
  if ((url || '').includes('github.com')) return <GitHubMark size={size} />;
  return <div style={{width: size * 0.6, height: size * 0.6, borderRadius: '50%', border: `10px solid ${rgba(C.accent, 0.35)}`}} />;
};

const BrowserBar = ({url, typed}) => {
  const C = useC();
  return (
    <div style={{height: STAGE.bar, background: C.browserBar, display: 'flex', alignItems: 'center', gap: 22,
      padding: '0 24px', borderBottom: '1px solid rgba(255,255,255,0.08)'}}>
      <div style={{display: 'flex', gap: 10}}>
        {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => (
          <div key={c} style={{width: 18, height: 18, borderRadius: 9, background: c}} />
        ))}
      </div>
      <div style={{flex: 1, height: 46, borderRadius: 23, background: C.panel, border: '1px solid rgba(255,255,255,0.1)',
        display: 'flex', alignItems: 'center', padding: '0 22px', fontFamily: MONO, fontSize: 27, color: '#C9D1D9',
        whiteSpace: 'nowrap', overflow: 'hidden'}}>
        <Lock />
        {url}
        {typed && <span style={{display: 'inline-block', width: 3, height: 30, background: C.accent, marginLeft: 3}} />}
      </div>
    </div>
  );
};

const Panel = ({start, end, browser, url, typed, enter = 'up', children}) => {
  const C = useC();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < t(start) || (end != null && f >= t(end))) return null;
  const s = spring({frame: f - t(start), fps, config: {damping: 20, stiffness: 140, mass: 0.8}});
  const out = end == null ? 1 : interpolate(f, [t(end) - 5, t(end)], [1, 0], CL);
  const dy = enter === 'up' ? (1 - s) * 120 : 0;
  const sc = enter === 'zoom' ? 0.9 + 0.1 * s : 1;
  return (
    <div style={{position: 'absolute', left: STAGE.left, top: STAGE.top, width: STAGE.width, height: STAGE.height,
      borderRadius: 28, overflow: 'hidden', border: '1px solid rgba(255,255,255,0.12)',
      background: browser ? C.panel : 'rgba(20,18,28,0.92)',
      boxShadow: `0 40px 120px rgba(0,0,0,0.6), 0 0 0 1px ${rgba(C.accent, 0.06)}`,
      opacity: Math.min(1, s * 1.4) * out, transform: `translateY(${dy}px) scale(${sc})`}}>
      {browser && <BrowserBar url={url} typed={typed} />}
      <div style={{position: 'relative', height: browser ? CONTENT_H : STAGE.height}}>{children}</div>
    </div>
  );
};

// ---------- scenes ----------

const IntroScene = () => {
  const {T, intro} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const full = intro.url;
  const n = Math.round(interpolate(f, [t(T.type0), t(T.type1)], [0, full.length], CL));
  const loaded = interpolate(f, [t(T.type1), t(T.type1) + 7], [0, 1], CL);
  const bar = interpolate(f, [t(T.type1), t(T.type1) + 8], [0, 100], CL);
  const region = lerpRegion(f, intro.from, intro.to, t(T.type1), t(T.s2));
  return (
    <Panel start={0} end={T.s2} browser url={full.slice(0, n)} typed={f < t(T.type1) + 6}>
      <div style={{position: 'absolute', inset: 0, opacity: loaded}}>
        <Shot src={intro.src} cssW={intro.cssW} region={region}>
          {(scale) => intro.highlight && (
            <Highlight scale={scale} box={intro.highlight} start={T.free} color={C.accent} />
          )}
        </Shot>
      </div>
      {loaded < 1 && (
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
          opacity: 1 - loaded}}><LoadingMark url={full} /></div>
      )}
      <div style={{position: 'absolute', top: 0, left: 0, height: 5, width: `${bar}%`, background: C.accent,
        opacity: bar > 0 && bar < 100 ? 1 : 0}} />
    </Panel>
  );
};

const Chip = ({name, at, size}) => {
  const C = useC();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - t(at), fps, config: {damping: 14, stiffness: 220, mass: 0.6}});
  const shown = f >= t(at);
  const glow = interpolate(f, [t(at), t(at) + 12], [1, 0], CL);
  return (
    <span style={{display: 'inline-block', fontFamily: MONO, fontWeight: 500, fontSize: size, color: '#ECE7FA',
      background: rgba(C.accent, 0.1 + 0.25 * glow), border: `1.5px solid ${rgba(C.accent, 0.45)}`,
      borderRadius: 12, padding: '8px 15px', opacity: shown ? Math.min(1, s) : 0,
      transform: `scale(${shown ? 0.7 + 0.3 * Math.min(1.05, s) : 0.7})`, transformOrigin: 'left center',
      boxShadow: glow > 0 ? `0 0 ${24 * glow}px ${rgba(C.accent, 0.6 * glow)}` : 'none'}}>{name}</span>
  );
};

const StepsScene = () => {
  const {T, steps, n, unit, counter} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const all = steps.flatMap((s) => s.chips);
  const shownCount = all.filter(([, at]) => f >= t(at)).length;
  const active = steps.reduce((a, s, i) => (f >= t(s.at) ? i : a), -1);
  // Dense layout for long lists (more than 7 chips): smaller rows, top-aligned.
  const dense = all.length > 7;
  const chipSize = dense ? 28 : 32;
  const box = dense
    ? {padding: '30px 20px 0', display: 'flex', flexDirection: 'column', gap: 14}
    : {position: 'absolute', top: 0, left: 0, right: 0, bottom: 90, padding: '30px 20px 0',
      display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 18};
  const dot = dense ? 48 : 54;
  return (
    <Panel start={T.s2} end={T.s3}>
      <div style={box}>
        {steps.map((s, i) => {
          const on = f >= t(s.at);
          const isActive = i === active;
          const rowIn = interpolate(f, [t(T.s2) + i * 2, t(T.s2) + i * 2 + 8], [0, 1], CL);
          return (
            <div key={s.label + i} style={{display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: dense ? 10 : 12,
              padding: dense ? '14px 16px' : '20px 18px', borderRadius: dense ? 18 : 20, opacity: rowIn * (on ? 1 : 0.38),
              background: isActive ? rgba(C.primary, 0.28) : 'rgba(255,255,255,0.03)',
              border: `1.5px solid ${isActive ? rgba(C.accent, 0.55) : 'rgba(255,255,255,0.06)'}`}}>
              <div style={{width: dot, height: dot, borderRadius: dot / 2, display: 'flex', alignItems: 'center',
                justifyContent: 'center', fontFamily: SANS, fontWeight: 900, fontSize: dense ? 28 : 30,
                background: on ? C.accent : 'transparent', color: on ? C.onAccent : C.dim,
                border: `2px solid ${on ? C.accent : 'rgba(255,255,255,0.25)'}`}}>{i + 1}</div>
              <div style={{fontFamily: SANS, fontWeight: 800, fontSize: dense ? 32 : 36, color: on ? C.ink : C.dim, marginRight: 8}}>
                {s.label}
              </div>
              {s.chips.map(([name, at]) => <Chip key={name + at} name={name} at={at} size={chipSize} />)}
            </div>
          );
        })}
      </div>
      {counter !== false && (
        <div style={{position: 'absolute', right: 30, bottom: 26, fontFamily: SANS, fontWeight: 900, fontSize: 44,
          color: C.yellow}}>
          {shownCount}<span style={{color: C.dim, fontWeight: 700}}> / {n} {unit}</span>
        </div>
      )}
    </Panel>
  );
};

// Optional "before" card: a generic approach that gets struck through as the voice dismisses it.
const ContrastCard = () => {
  const {T, contrast} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < t(T.s3) || f >= t(T.s4)) return null;
  const s = spring({frame: f - t(T.s3), fps, config: {damping: 18, stiffness: 160}});
  const out = interpolate(f, [t(T.s4) - 5, t(T.s4)], [1, 0], CL);
  return (
    <div style={{position: 'absolute', left: 110, top: 740, width: 860, borderRadius: 26, background: '#14121B',
      border: '1px solid rgba(255,255,255,0.12)', padding: '30px 40px 44px', opacity: Math.min(1, s) * out,
      transform: `translateY(${(1 - s) * 80}px) rotate(${(1 - s) * -3}deg)`, boxShadow: '0 30px 90px rgba(0,0,0,0.55)'}}>
      <div style={{fontFamily: MONO, fontSize: 28, color: C.dim, marginBottom: 26}}>{contrast.file}</div>
      {contrast.lines.map((l, i) => {
        const w = interpolate(f, [t(T.strike) - 6 + i * 3, t(T.strike) + 1 + i * 3], [0, 100], CL);
        return (
          <div key={l + i} style={{position: 'relative', fontFamily: MONO, fontSize: 50, color: C.ink, lineHeight: 1.5}}>
            {l}
            {w > 0 && (
              <div style={{position: 'absolute', left: -6, top: '52%', height: 7, width: `calc(${w}% + 12px)`,
                background: C.red, borderRadius: 4}} />
            )}
          </div>
        );
      })}
    </div>
  );
};

// Overlay "text": a small line, then one big line that lands on T.moneyLand.
const TextOverlay = ({ov}) => {
  const {T} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const numIn = interpolate(f, [t(T.money), t(T.money) + 6], [0, 1], CL);
  const land = spring({frame: f - t(T.moneyLand), fps: FPS, config: {damping: 10, stiffness: 200, mass: 0.6}});
  const bigIn = interpolate(f, [t(T.moneyLand) - 3, t(T.moneyLand) + 4], [0, 1], CL);
  const size = Math.min(170, Math.floor(940 / (ov.big.length * 0.55)));
  return (
    <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center',
      justifyContent: 'center', opacity: numIn, padding: '0 40px', textAlign: 'center'}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 58, color: C.ink, letterSpacing: -0.5}}>{ov.pre}</div>
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: size, color: C.yellow, letterSpacing: -4, lineHeight: 1.02,
        marginTop: 10, opacity: bigIn, transform: `scale(${f >= t(T.moneyLand) ? 1 + 0.08 * (1 - land) : 0.92})`,
        textShadow: `0 10px 60px ${rgba(C.yellow, 0.35)}`}}>{ov.big}</div>
    </div>
  );
};

// Overlay "count": a number counts up from 0 to value between T.money and T.moneyLand.
const CountOverlay = ({ov}) => {
  const {T} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const v = interpolate(f, [t(T.money), t(T.moneyLand)], [0, ov.value], {...CL, easing: Easing.out(Easing.cubic)});
  const land = spring({frame: f - t(T.moneyLand), fps: FPS, config: {damping: 10, stiffness: 200, mass: 0.6}});
  const numIn = interpolate(f, [t(T.money), t(T.money) + 6], [0, 1], CL);
  const tagIn = interpolate(f, [t(T.tag), t(T.tag) + 7], [0, 1], CL);
  const shown = `${ov.prefix || ''}${Math.round(v).toLocaleString('en-US')}${ov.suffix || ''}`;
  const finalLen = `${ov.prefix || ''}${Number(ov.value).toLocaleString('en-US')}${ov.suffix || ''}`.length;
  const size = Math.min(260, Math.floor(980 / (finalLen * 0.62)));
  return (
    <div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center',
      justifyContent: 'center', opacity: numIn}}>
      {ov.pre && <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 58, color: C.ink, letterSpacing: -0.5}}>{ov.pre}</div>}
      <div style={{fontFamily: SANS, fontWeight: 900, fontSize: size, color: C.yellow, letterSpacing: -10, lineHeight: 1,
        transform: `scale(${f >= t(T.moneyLand) ? 1 + 0.08 * (1 - land) : 1})`,
        textShadow: `0 10px 60px ${rgba(C.yellow, 0.35)}`}}>
        {shown}
      </div>
      {ov.post && (
        <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 60, color: C.ink, marginTop: 10, opacity: tagIn,
          transform: `translateY(${(1 - tagIn) * 20}px)`}}>{ov.post}</div>
      )}
    </div>
  );
};

const ProofScene = () => {
  const {T, proof, overlay} = useCfg();
  const C = useC();
  const f = useCurrentFrame();
  const panEnd = overlay ? T.money : T.end;
  const region = lerpRegion(f, proof.from, proof.to, t(T.s4), t(panEnd));
  const chip = interpolate(f, [t(T.s4) + 10, t(T.s4) + 16], [0, 1], CL);
  const dim = overlay ? interpolate(f, [t(T.money) - 4, t(T.money) + 4], [0, 0.86], CL) : 0;
  const blur = overlay ? interpolate(f, [t(T.money) - 4, t(T.money) + 4], [0, 7], CL) : 0;
  return (
    <Panel start={T.s4} end={T.end} browser url={proof.url} enter="zoom">
      <div style={{position: 'absolute', inset: 0, filter: `blur(${blur}px)`}}>
        <Shot src={proof.src} cssW={proof.cssW} region={region}>
          {(scale) => (proof.highlights || []).map((h, i) => (
            <Highlight key={i} scale={scale} box={h.box} start={T.s4 + (h.delay ?? 0.15 + 0.2 * i)}
              color={colorOf(C, h.color, C.yellow)} />
          ))}
        </Shot>
        {proof.label && (
          <div style={{position: 'absolute', right: 28, bottom: 34, background: C.yellow, color: '#111', fontFamily: SANS,
            fontWeight: 900, fontSize: 46, padding: '10px 24px', borderRadius: 16, opacity: chip,
            transform: `scale(${0.8 + 0.2 * chip})`, boxShadow: '0 12px 40px rgba(0,0,0,0.5)'}}>
            {proof.label}
          </div>
        )}
      </div>
      <div style={{position: 'absolute', inset: 0, background: `rgba(6,5,10,${dim})`}} />
      {overlay?.type === 'text' && f >= t(T.money) && <TextOverlay ov={overlay} />}
      {overlay?.type === 'count' && f >= t(T.money) && <CountOverlay ov={overlay} />}
    </Panel>
  );
};

const EndCard = () => {
  const cfg = useCfg();
  const C = useC();
  const {T, end} = cfg;
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < t(T.end)) return null;
  const total = framesFor(cfg);
  const s = (d) => Math.min(1, spring({frame: f - t(T.end) - d, fps, config: {damping: 16, stiffness: 160, mass: 0.7}}));
  const bgY = interpolate(f, [t(T.end), total], [0, 700], CL);
  const fade = interpolate(f, [t(T.end), t(T.end) + 8], [0, 1], CL);
  const full = end.url;
  const n = Math.round(interpolate(f, [t(T.url0), t(T.url1)], [0, full.length], CL));
  const row = (d, extra) => ({opacity: s(d), transform: `translateY(${(1 - s(d)) * 40}px)`, ...extra});
  return (
    <AbsoluteFill style={{opacity: fade}}>
      {end.bg && (
        <AbsoluteFill style={{overflow: 'hidden', opacity: 0.16}}>
          <Img src={staticFile(end.bg)} style={{width: 1500, marginLeft: -60, transform: `translateY(${-bgY}px)`}} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{background: `radial-gradient(800px 900px at 50% 50%, ${rgba(C.bg, 0.93)}, ${rgba(C.bg, 0.6)})`}} />
      <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
        gap: 30, paddingTop: 260, paddingBottom: 260}}>
        {full.includes('github.com') && <div style={row(0, {})}><GitHubMark size={120} fill={C.accent} /></div>}
        <div style={row(2, {background: C.primary, color: '#fff', fontFamily: MONO, fontWeight: 600,
          fontSize: Math.min(46, Math.floor(1400 / Math.max(full.length, 1))),
          padding: '22px 34px', borderRadius: 22, boxShadow: `0 20px 60px ${rgba(C.primary, 0.45)}`, minWidth: 760,
          textAlign: 'center'})}>
          {full.slice(0, n)}
          {n < full.length && <span style={{display: 'inline-block', width: 4, height: 44, background: '#fff', marginLeft: 3,
            verticalAlign: 'middle'}} />}
        </div>
        {end.command && (
          <div style={row(5, {background: '#15131C', border: '1px solid rgba(255,255,255,0.14)', color: C.ink, fontFamily: MONO,
            fontSize: Math.min(36, Math.floor(1500 / (end.command.length + 2))), padding: '18px 28px', borderRadius: 18})}>
            <span style={{color: C.dim}}>$ </span>{end.command}
          </div>
        )}
        {end.tagline && (
          <div style={row(8, {fontFamily: SANS, fontWeight: 800, fontSize: 52, color: C.ink, marginTop: 14})}>
            <Marked text={end.tagline} color={C.yellow} />
          </div>
        )}
        {end.site && <div style={row(11, {fontFamily: SANS, fontWeight: 700, fontSize: 40, color: C.dim})}>{end.site}</div>}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Sfx = ({at, name, vol}) => (
  <Sequence from={t(at)}>
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={vol} />
  </Sequence>
);

export const Promo = ({cfg}) => {
  const C = {...DEFAULT_COLORS, ...(cfg.brand?.colors || {})};
  const {T, steps} = cfg;
  const kicker = cfg.kicker;
  return (
    <Ctx.Provider value={{cfg, C}}>
      <AbsoluteFill style={{fontFamily: SANS}}>
        <Background />

        {kicker && (
          <Badge start={0} end={T.s2}>
            {kicker.pill && <Pill>{kicker.pill}</Pill>}
            {kicker.text && <BadgeText>{kicker.text}</BadgeText>}
          </Badge>
        )}
        {cfg.preHook && <Title start={0.1} end={T.hook} text={cfg.preHook} color={C.primary} />}
        <Title start={cfg.preHook ? T.hook : 0.1} end={T.s2} text={cfg.hook} color={C.primary}
          sub={cfg.hookSub} subStart={T.free} />

        {steps.map((s, i) => {
          const next = i < steps.length - 1 ? steps[i + 1].at : T.s3;
          return (
            <React.Fragment key={s.title + i}>
              <Badge start={i === 0 ? T.s2 : s.at} end={next}>
                <Pill>{cfg.badge}</Pill>
                <BadgeText>step {i + 1} of {steps.length}</BadgeText>
              </Badge>
              <Title start={s.at} end={next} text={s.title} color={C.primary} quickOut={i < steps.length - 1} />
            </React.Fragment>
          );
        })}

        {cfg.contrast && <Title start={T.s3 + 0.1} end={T.s4} text={cfg.contrast.title} color={C.red} />}
        <Title start={T.s4 + 0.05} end={T.end} text={cfg.proof.title} color={C.green} />

        <IntroScene />
        <StepsScene />
        {cfg.contrast && <ContrastCard />}
        <ProofScene />
        <EndCard />
        {cfg.end.title && <Title start={T.end + 0.05} text={cfg.end.title} color={C.primary} />}
        <ProgressBar />

        <Sequence from={t(cfg.voOffset ?? 0.2)}><Audio src={staticFile(cfg.vo)} /></Sequence>
        <Sfx at={0} name="whoosh" vol={0.3} />
        <Sfx at={0.12} name="pop" vol={0.4} />
        <Sfx at={T.type0} name="typing" vol={0.2} />
        <Sfx at={T.s2} name="whoosh" vol={0.26} />
        {steps.map((s, i) => <Sfx key={'p' + i} at={s.at} name="pop" vol={0.28} />)}
        <Sfx at={T.s3} name="whoosh" vol={0.26} />
        {cfg.contrast && <Sfx at={T.strike} name="pop" vol={0.32} />}
        {cfg.contrast && <Sfx at={T.s4} name="whoosh" vol={0.26} />}
        {cfg.overlay && <Sfx at={T.moneyLand} name="chime" vol={0.3} />}
        <Sfx at={T.end} name="whoosh" vol={0.26} />
        <Sfx at={T.url0} name="typing" vol={0.18} />
      </AbsoluteFill>
    </Ctx.Provider>
  );
};
