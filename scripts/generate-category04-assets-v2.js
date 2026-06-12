const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const outRoot = path.join(root, 'assets', 'generated', 'category04_v2');
const iconDir = path.join(outRoot, 'icons');
const bgDir = path.join(outRoot, 'backgrounds');
const previewDir = path.join(outRoot, 'preview');
const renderScale = 2;

for (const dir of [iconDir, bgDir, previewDir]) {
  fs.mkdirSync(dir, { recursive: true });
}

const defs = `
  <defs>
    <filter id="glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feColorMatrix in="blur" type="matrix" values="0 0 0 0 0.15 0 0 0 0 0.86 0 0 0 0 1 0 0 0 .82 0" result="cyan"/>
      <feMerge><feMergeNode in="cyan"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="goldGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feColorMatrix in="blur" type="matrix" values="0 0 0 0 1 0 0 0 0 .72 0 0 0 0 .12 0 0 0 .9 0" result="gold"/>
      <feMerge><feMergeNode in="gold"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <radialGradient id="blueOrb" cx="35%" cy="24%" r="72%">
      <stop offset="0" stop-color="#bff7ff"/>
      <stop offset=".22" stop-color="#58d8ff"/>
      <stop offset="1" stop-color="#124b9f"/>
    </radialGradient>
    <linearGradient id="blueStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#8af5ff"/>
      <stop offset=".55" stop-color="#2f91ff"/>
      <stop offset="1" stop-color="#0850a7"/>
    </linearGradient>
    <radialGradient id="goldOrb" cx="35%" cy="22%" r="75%">
      <stop offset="0" stop-color="#fff5c9"/>
      <stop offset=".32" stop-color="#ffc84a"/>
      <stop offset="1" stop-color="#5a3200"/>
    </radialGradient>
    <linearGradient id="goldStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff4a8"/>
      <stop offset=".55" stop-color="#ffc33d"/>
      <stop offset="1" stop-color="#8c5500"/>
    </linearGradient>
    <linearGradient id="greenStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#c5ffe1"/>
      <stop offset=".55" stop-color="#47e893"/>
      <stop offset="1" stop-color="#0a7c52"/>
    </linearGradient>
    <linearGradient id="purpleStroke" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#e8d7ff"/>
      <stop offset=".55" stop-color="#9a6fff"/>
      <stop offset="1" stop-color="#4b2cac"/>
    </linearGradient>
    <linearGradient id="panelFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#08386f" stop-opacity=".9"/>
      <stop offset=".45" stop-color="#06234d" stop-opacity=".78"/>
      <stop offset="1" stop-color="#020e24" stop-opacity=".92"/>
    </linearGradient>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="#6af2ff" stop-opacity=".9"/>
      <stop offset=".25" stop-color="#228fff" stop-opacity=".42"/>
      <stop offset=".62" stop-color="#093b85" stop-opacity=".18"/>
      <stop offset="1" stop-color="#001225" stop-opacity="0"/>
    </radialGradient>
  </defs>`;

function svg(width, height, body, extraDefs = '') {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">${defs}${extraDefs}${body}</svg>`;
}

function ring(cx = 64, cy = 64, r = 46, stroke = 'url(#blueStroke)') {
  return `
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="rgba(3,22,54,.18)" stroke="${stroke}" stroke-width="2.4" filter="url(#glow)"/>
    <circle cx="${cx}" cy="${cy}" r="${r - 7}" fill="rgba(14,77,145,.18)" stroke="rgba(205,248,255,.45)" stroke-width="1"/>
    <circle cx="${cx}" cy="${cy}" r="${r + 6}" fill="none" stroke="${stroke}" stroke-width="1" opacity=".35" stroke-dasharray="5 5"/>`;
}

function eggShape(x, y, w, h, fill = 'url(#goldOrb)') {
  return `<ellipse cx="${x}" cy="${y}" rx="${w / 2}" ry="${h / 2}" fill="${fill}" filter="url(#goldGlow)"/>
    <ellipse cx="${x - w * .18}" cy="${y - h * .22}" rx="${w * .13}" ry="${h * .11}" fill="#fff9dc" opacity=".95"/>`;
}

const iconAssets = [
  {
    file: 'cat04v2-metric-trade-amount.png',
    label: 'top metric trade amount icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring()}
      <ellipse cx="58" cy="39" rx="24" ry="10" fill="#1c6ed6" stroke="#8ceeff" stroke-width="2"/>
      <path d="M34 39v46c0 6 11 11 24 11s24-5 24-11V39" fill="rgba(36,124,220,.45)" stroke="#63d9ff" stroke-width="2"/>
      <path d="M34 54c0 6 11 11 24 11s24-5 24-11M34 70c0 6 11 11 24 11s24-5 24-11" fill="none" stroke="#73dfff" stroke-width="2"/>
      <circle cx="82" cy="78" r="19" fill="rgba(15,69,154,.92)" stroke="#7deeff" stroke-width="2" filter="url(#glow)"/>
      <path d="M82 65v26M74 73c0-5 16-5 16 0 0 8-16 4-16 12 0 6 17 6 17 0" fill="none" stroke="#ffd765" stroke-width="3" stroke-linecap="round"/>
    `)
  },
  {
    file: 'cat04v2-metric-brand-share.png',
    label: 'top metric brand share shield icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 46, 'url(#goldStroke)')}
      <path d="M64 24l34 13v23c0 24-14 39-34 48-20-9-34-24-34-48V37z" fill="rgba(255,188,52,.3)" stroke="#ffe88b" stroke-width="3" filter="url(#goldGlow)"/>
      <path d="M50 64l9 10 20-25" fill="none" stroke="#fff7c7" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
    `)
  },
  {
    file: 'cat04v2-metric-function-growth.png',
    label: 'top metric function growth chart icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring()}
      <path d="M34 86h62M42 82V61M60 82V50M78 82V37" stroke="#92eaff" stroke-width="8" stroke-linecap="round"/>
      <path d="M36 68l20-17 17 8 25-29" fill="none" stroke="#cce8ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>
      <path d="M92 31l11-2-1 12" fill="none" stroke="#cce8ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    `)
  },
  {
    file: 'cat04v2-metric-edible-premium.png',
    label: 'top metric edible premium golden egg icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 46, 'url(#goldStroke)')}
      ${eggShape(64, 60, 42, 58)}
      <ellipse cx="64" cy="91" rx="31" ry="7" fill="none" stroke="#ffd36a" stroke-width="3" opacity=".85"/>
    `)
  },
  {
    file: 'cat04v2-metric-egg-product-volume.png',
    label: 'top metric egg product volume cube icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring()}
      <path d="M64 27l32 18-32 18-32-18z" fill="rgba(69,194,255,.3)" stroke="#aaf5ff" stroke-width="3"/>
      <path d="M32 45v37l32 19V63zM96 45v37l-32 19V63z" fill="rgba(31,120,218,.42)" stroke="#67ddff" stroke-width="3"/>
      <path d="M64 63v38M48 54l32-18M80 54L48 36" stroke="#bff7ff" stroke-width="2" opacity=".75"/>
    `)
  },
  {
    file: 'cat04v2-metric-new-products.png',
    label: 'top metric new products badge icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 46, 'url(#greenStroke)')}
      <path d="M64 20l8 10 13-2 3 13 12 6-6 12 6 12-12 6-3 13-13-2-8 10-8-10-13 2-3-13-12-6 6-12-6-12 12-6 3-13 13 2z" fill="rgba(64,230,151,.2)" stroke="#9cffc3" stroke-width="3" filter="url(#glow)"/>
      <path d="M43 66V50l24 29V53M79 51h16M79 65h14M79 79h17" fill="none" stroke="#d9fff0" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    `)
  },
  {
    file: 'cat04v2-node-chicken.png',
    label: 'orbit node chicken icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      <path d="M62 78c-16 0-27-11-27-25 0-14 10-25 25-25 7 0 13 3 18 8 4-2 8-1 11 2 4 4 3 11-2 15 2 4 2 9 1 13-3 8-12 12-26 12z" fill="url(#goldOrb)" stroke="#fff0a9" stroke-width="2.4" filter="url(#goldGlow)"/>
      <path d="M46 80c-5 5-6 10-4 16M62 80v16M79 76c2 6 5 10 10 14" stroke="#ffe29a" stroke-width="4" stroke-linecap="round"/>
      <circle cx="73" cy="43" r="3" fill="#2a1800"/>
      <path d="M85 48l14 4-13 6" fill="#ffb23e" stroke="#ffe29a" stroke-width="1"/>
    `)
  },
  {
    file: 'cat04v2-node-duck.png',
    label: 'orbit node duck icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      <path d="M38 72c5-20 22-31 42-25 10 3 16 10 17 20 2 18-16 29-38 27-12-1-20-8-21-22z" fill="url(#goldOrb)" stroke="#fff0a9" stroke-width="2.4" filter="url(#goldGlow)"/>
      <path d="M69 47c2-14 20-17 27-5 4 7 2 15-5 19" fill="none" stroke="#fff0a9" stroke-width="8" stroke-linecap="round"/>
      <path d="M95 47l17 3-16 8" fill="#ffb23e" stroke="#ffe29a" stroke-width="1"/>
      <circle cx="88" cy="42" r="3" fill="#2a1800"/>
    `)
  },
  {
    file: 'cat04v2-node-goose.png',
    label: 'orbit node goose icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      <path d="M42 78c7-19 25-25 42-16 13 7 17 21 9 30-9 11-36 8-50-1-5-3-5-8-1-13z" fill="url(#goldOrb)" stroke="#fff0a9" stroke-width="2.5" filter="url(#goldGlow)"/>
      <path d="M79 61c6-11 3-27-9-37" fill="none" stroke="#fff4c0" stroke-width="9" stroke-linecap="round"/>
      <path d="M66 22c10-4 22-1 27 8 4 8 1 16-5 21" fill="none" stroke="#fff4c0" stroke-width="8" stroke-linecap="round"/>
      <path d="M91 34l16 4-15 7" fill="#ffb23e" stroke="#ffe29a" stroke-width="1"/>
      <circle cx="84" cy="31" r="3" fill="#2a1800"/>
    `)
  },
  {
    file: 'cat04v2-node-quail-eggs.png',
    label: 'orbit node quail eggs icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      ${eggShape(48, 70, 28, 38, '#f4ddb4')}
      ${eggShape(70, 58, 30, 42, '#f5e0b9')}
      ${eggShape(82, 82, 27, 36, '#ead2a8')}
      <g fill="#7e5c36" opacity=".86">
        <circle cx="47" cy="64" r="3"/><circle cx="55" cy="76" r="2.5"/><circle cx="69" cy="53" r="3"/><circle cx="77" cy="67" r="2.4"/><circle cx="85" cy="80" r="3"/><circle cx="77" cy="91" r="2.5"/>
      </g>
    `)
  },
  {
    file: 'cat04v2-node-liquid-egg.png',
    label: 'orbit node liquid egg bottle icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      <path d="M53 31h22v12c9 5 14 17 14 31 0 19-10 31-25 31S39 93 39 74c0-14 5-26 14-31z" fill="rgba(255,178,47,.45)" stroke="#fff0a9" stroke-width="3" filter="url(#goldGlow)"/>
      <rect x="53" y="21" width="22" height="14" rx="4" fill="#ffe39a" stroke="#fff6c7" stroke-width="2"/>
      <path d="M44 71c8 7 18 8 28 2 7-4 12-4 17 0v20c-4 9-13 13-25 13-13 0-21-6-25-16V73c2-2 3-2 5-2z" fill="#ffba38" opacity=".9"/>
      <ellipse cx="61" cy="58" rx="9" ry="13" fill="#fff5cf" opacity=".92"/>
    `)
  },
  {
    file: 'cat04v2-node-egg-powder.png',
    label: 'orbit node egg powder bowl icon',
    width: 128,
    height: 128,
    svg: svg(128, 128, `
      ${ring(64, 64, 50, 'url(#goldStroke)')}
      <path d="M34 76h60c-1 18-13 28-30 28S36 94 34 76z" fill="rgba(255,197,86,.42)" stroke="#fff0a9" stroke-width="3" filter="url(#goldGlow)"/>
      <ellipse cx="64" cy="76" rx="31" ry="9" fill="#fff0b0" stroke="#ffe08a" stroke-width="2"/>
      <path d="M44 75c6-21 17-35 32-45 6 15 8 31 8 45z" fill="url(#goldOrb)" opacity=".95"/>
      <path d="M54 75c8-15 15-25 22-33" stroke="#fff5ca" stroke-width="2" opacity=".7"/>
    `)
  },
  {
    file: 'cat04v2-node-core-egg.png',
    label: 'center core egg icon',
    width: 160,
    height: 160,
    svg: svg(160, 160, `
      <circle cx="80" cy="80" r="74" fill="url(#coreGlow)"/>
      <circle cx="80" cy="80" r="54" fill="rgba(6,45,92,.45)" stroke="rgba(112,235,255,.45)" stroke-width="2" filter="url(#glow)"/>
      <ellipse cx="80" cy="78" rx="31" ry="43" fill="url(#goldOrb)" filter="url(#goldGlow)"/>
      <ellipse cx="68" cy="56" rx="8" ry="12" fill="#fff8dd" opacity=".96"/>
    `)
  },
  {
    file: 'cat04v2-type-ordinary-egg.png',
    label: 'center sector ordinary egg icon',
    width: 96,
    height: 96,
    svg: svg(96, 96, `
      ${ring(48, 48, 34, 'url(#blueStroke)')}
      <path d="M33 60c3-16 15-25 28-22 9 2 14 9 13 18-1 13-13 20-27 18-8-1-13-6-14-14z" fill="url(#blueOrb)" stroke="#d7f8ff" stroke-width="2"/>
      <path d="M43 42c-1-9 10-16 19-8" fill="none" stroke="#d7f8ff" stroke-width="5" stroke-linecap="round"/>
    `)
  },
  {
    file: 'cat04v2-type-brand-egg.png',
    label: 'center sector brand egg icon',
    width: 96,
    height: 96,
    svg: svg(96, 96, `
      ${ring(48, 48, 34, 'url(#greenStroke)')}
      <path d="M48 18l24 10v17c0 17-10 27-24 34-14-7-24-17-24-34V28z" fill="rgba(74,230,148,.28)" stroke="#b9ffd7" stroke-width="2.5" filter="url(#glow)"/>
      <path d="M37 48l7 7 15-19" fill="none" stroke="#eafff4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
    `)
  },
  {
    file: 'cat04v2-type-function-egg.png',
    label: 'center sector function egg icon',
    width: 96,
    height: 96,
    svg: svg(96, 96, `
      ${ring(48, 48, 34, 'url(#purpleStroke)')}
      <path d="M25 60l16-15 13 8 18-25" fill="none" stroke="#f0e9ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>
      <path d="M69 29l8-1-1 9" fill="none" stroke="#f0e9ff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>
      <circle cx="35" cy="63" r="5" fill="#c8b5ff"/><circle cx="52" cy="51" r="5" fill="#9f7bff"/>
    `)
  }
];

const bgAssets = [
  {
    file: 'cat04v2-bg-title-frame.png',
    label: 'header title cyan frame',
    width: 680,
    height: 72,
    svg: svg(680, 72, `
      <rect width="680" height="72" fill="transparent"/>
      <path d="M98 14h140l20 22h164l20-22h140M54 32h152M474 32h152" fill="none" stroke="#13a8ff" stroke-width="2" opacity=".8" filter="url(#glow)"/>
      <path d="M236 17l25 26h158l25-26" fill="rgba(0,82,156,.2)" stroke="#4bdcff" stroke-width="2" filter="url(#glow)"/>
      <path d="M264 50h152" stroke="#19d8ff" stroke-width="3" opacity=".55"/>
      <g opacity=".7" stroke="#2dcfff" stroke-width="1"><path d="M134 7h54M492 7h54M188 65h86M406 65h86"/></g>
    `)
  },
  {
    file: 'cat04v2-bg-metric-card.png',
    label: 'metric card luminous background',
    width: 320,
    height: 86,
    svg: svg(320, 86, `
      <rect x="2" y="2" width="316" height="82" rx="5" fill="url(#panelFill)" stroke="rgba(46,172,255,.72)" stroke-width="1.5"/>
      <path d="M4 4h312v18H4z" fill="rgba(28,120,228,.22)"/>
      <path d="M12 7h84M224 78h82" stroke="#3de7ff" stroke-width="1.5" opacity=".55" filter="url(#glow)"/>
      <path d="M0 25h320M86 2v82" stroke="rgba(103,214,255,.16)" stroke-width="1"/>
      <circle cx="70" cy="43" r="44" fill="url(#coreGlow)" opacity=".32"/>
    `)
  },
  {
    file: 'cat04v2-bg-panel-frame.png',
    label: 'chart panel luminous frame',
    width: 480,
    height: 260,
    svg: svg(480, 260, `
      <rect x="1.5" y="1.5" width="477" height="257" rx="5" fill="url(#panelFill)" stroke="rgba(32,181,255,.72)" stroke-width="2"/>
      <path d="M2 34h476M34 2h122M324 2h122M34 258h122M324 258h122" stroke="rgba(70,222,255,.5)" stroke-width="1.5" filter="url(#glow)"/>
      <path d="M8 8h26M8 8v26M472 8h-26M472 8v26M8 252h26M8 252v-26M472 252h-26M472 252v-26" stroke="#27ddff" stroke-width="3" opacity=".72"/>
      <g opacity=".18" stroke="#69d8ff" stroke-width="1">
        <path d="M20 70h440M20 116h440M20 162h440M20 208h440"/>
        <path d="M80 42v200M160 42v200M240 42v200M320 42v200M400 42v200"/>
      </g>
    `)
  },
  {
    file: 'cat04v2-bg-center-system.png',
    label: 'center system panel background',
    width: 930,
    height: 470,
    svg: svg(930, 470, `
      <rect width="930" height="470" fill="#02132f"/>
      <rect x="1.5" y="1.5" width="927" height="467" rx="5" fill="rgba(3,24,58,.62)" stroke="rgba(31,180,255,.72)" stroke-width="2"/>
      <circle cx="465" cy="220" r="285" fill="url(#coreGlow)" opacity=".38"/>
      <g opacity=".22" stroke="#42caff" stroke-width="1">
        <path d="M0 60h930M0 130h930M0 200h930M0 270h930M0 340h930M0 410h930"/>
        <path d="M90 0v470M180 0v470M270 0v470M360 0v470M450 0v470M540 0v470M630 0v470M720 0v470M810 0v470"/>
      </g>
      <g opacity=".22" stroke="#58dcff" stroke-width="1">
        <path d="M58 409L210 330 338 370 522 288 705 330 870 236"/>
        <path d="M102 92L258 178 428 122 566 195 756 96"/>
      </g>
      <g fill="#8eefff" opacity=".25">
        <circle cx="132" cy="88" r="3"/><circle cx="218" cy="321" r="3"/><circle cx="368" cy="118" r="3"/><circle cx="612" cy="368" r="3"/><circle cx="824" cy="148" r="3"/>
      </g>
    `)
  },
  {
    file: 'cat04v2-bg-orbit-rings.png',
    label: 'transparent orbital rings for category system',
    width: 760,
    height: 460,
    svg: svg(760, 460, `
      <rect width="760" height="460" fill="transparent"/>
      <g transform="translate(380 230)" fill="none">
        <ellipse rx="315" ry="178" stroke="rgba(153,232,255,.22)" stroke-width="1.4"/>
        <ellipse rx="272" ry="150" stroke="rgba(153,232,255,.2)" stroke-width="1.2"/>
        <ellipse rx="225" ry="121" stroke="rgba(153,232,255,.18)" stroke-width="1.1"/>
        <ellipse rx="174" ry="92" stroke="rgba(153,232,255,.18)" stroke-width="1.1"/>
        <ellipse rx="304" ry="168" stroke="rgba(255,255,255,.52)" stroke-width="1.2" stroke-dasharray="7 9"/>
        <circle r="95" stroke="rgba(65,211,255,.16)" stroke-width="1"/>
        <circle r="64" stroke="rgba(65,211,255,.14)" stroke-width="1"/>
      </g>
      <g stroke="rgba(255,197,72,.5)" stroke-width="1.2" filter="url(#goldGlow)">
        <path d="M380 230L380 36"/><path d="M380 230L598 88"/><path d="M380 230L670 230"/>
        <path d="M380 230L594 365"/><path d="M380 230L380 424"/><path d="M380 230L102 330"/>
      </g>
    `)
  },
  {
    file: 'cat04v2-bg-core-glow.png',
    label: 'transparent center core glow',
    width: 360,
    height: 300,
    svg: svg(360, 300, `
      <rect width="360" height="300" fill="transparent"/>
      <ellipse cx="180" cy="150" rx="170" ry="125" fill="url(#coreGlow)"/>
      <ellipse cx="180" cy="150" rx="112" ry="78" fill="none" stroke="rgba(77,225,255,.35)" stroke-width="1.5"/>
      <ellipse cx="180" cy="150" rx="76" ry="52" fill="none" stroke="rgba(77,225,255,.22)" stroke-width="1"/>
      <circle cx="180" cy="150" r="42" fill="rgba(5,34,78,.52)" stroke="rgba(104,233,255,.5)" filter="url(#glow)"/>
    `)
  },
  {
    file: 'cat04v2-bg-product-card.png',
    label: 'new product card background',
    width: 150,
    height: 180,
    svg: svg(150, 180, `
      <rect x="1.5" y="1.5" width="147" height="177" rx="5" fill="rgba(7,43,87,.72)" stroke="rgba(63,183,255,.62)" stroke-width="1.5"/>
      <path d="M8 8h48M102 172h38" stroke="#3de7ff" stroke-width="1" opacity=".55" filter="url(#glow)"/>
      <circle cx="116" cy="32" r="38" fill="url(#coreGlow)" opacity=".22"/>
      <path d="M1 40h148" stroke="rgba(120,210,255,.16)"/>
    `)
  },
  {
    file: 'cat04v2-bg-page-tech.png',
    label: 'full page dark tech background',
    width: 1672,
    height: 941,
    svg: svg(1672, 941, `
      <rect width="1672" height="941" fill="#000914"/>
      <circle cx="836" cy="92" r="520" fill="rgba(0,103,200,.24)"/>
      <circle cx="836" cy="840" r="460" fill="rgba(0,88,160,.18)"/>
      <g opacity=".14" stroke="#45d6ff" stroke-width="1">
        ${Array.from({ length: 18 }, (_, i) => `<path d="M0 ${i * 58 + 12}h1672"/>`).join('')}
        ${Array.from({ length: 18 }, (_, i) => `<path d="M${i * 98 + 22} 0v941"/>`).join('')}
      </g>
      <g opacity=".18" stroke="#3bdfff">
        <path d="M65 820L260 690 390 738 560 626 760 684 922 520 1180 592 1540 260"/>
        <path d="M136 96L330 188 520 122 720 232 910 160 1200 228 1510 92"/>
      </g>
    `)
  }
];

async function renderSvg(page, asset, dir) {
  const filePath = path.join(dir, asset.file);
  await page.setViewportSize({ width: asset.width, height: asset.height });
  await page.setContent(`<!doctype html><html><head><style>html,body{margin:0;width:100%;height:100%;background:transparent;overflow:hidden;}svg{display:block;}</style></head><body>${asset.svg}</body></html>`);
  await page.locator('svg').screenshot({ path: filePath, omitBackground: true });
  return {
    file: path.relative(outRoot, filePath).replace(/\\/g, '/'),
    width: asset.width * renderScale,
    height: asset.height * renderScale,
    type: dir === iconDir ? 'icon-transparent-png' : 'background-png',
    label: asset.label
  };
}

function contactSheetSvg(items) {
  const cellW = 176;
  const cellH = 158;
  const cols = 6;
  const rows = Math.ceil(items.length / cols);
  const width = cols * cellW;
  const height = rows * cellH + 34;
  const cards = items.map((item, i) => {
    const x = (i % cols) * cellW;
    const y = Math.floor(i / cols) * cellH + 34;
    const src = `data:image/png;base64,${fs.readFileSync(path.join(outRoot, item.file)).toString('base64')}`;
    return `
      <g transform="translate(${x},${y})">
        <rect x="8" y="8" width="${cellW - 16}" height="${cellH - 16}" rx="8" fill="#071b39" stroke="#145b9e"/>
        <image href="${src}" x="48" y="18" width="80" height="80" preserveAspectRatio="xMidYMid meet"/>
        <text x="${cellW / 2}" y="122" fill="#bfefff" font-family="Arial" font-size="10" text-anchor="middle">${item.file.split('/').pop()}</text>
      </g>`;
  }).join('');
  return svg(width, height, `
    <rect width="${width}" height="${height}" fill="#020a17"/>
    <text x="18" y="23" fill="#e9fbff" font-family="Arial" font-size="18" font-weight="700">Category04 v2 generated transparent PNG icons</text>
    ${cards}
  `);
}

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 128, height: 128 }, deviceScaleFactor: renderScale });

  const manifest = [];
  for (const asset of iconAssets) {
    manifest.push(await renderSvg(page, asset, iconDir));
  }
  for (const asset of bgAssets) {
    manifest.push(await renderSvg(page, asset, bgDir));
  }

  const sheet = {
    file: 'cat04v2-icon-contact-sheet.png',
    label: 'generated icon contact sheet',
    width: 1056,
    height: 1,
    svg: contactSheetSvg(manifest.filter((item) => item.type === 'icon-transparent-png'))
  };
  const m = sheet.svg.match(/width="(\d+)" height="(\d+)"/);
  sheet.width = Number(m[1]);
  sheet.height = Number(m[2]);
  manifest.push(await renderSvg(page, sheet, previewDir));

  await browser.close();

  const data = {
    generatedAt: new Date().toISOString(),
    sourcePrototype: 'assets/images/04-品类品种指数.png',
    note: 'New v2 assets. File names are unique and do not overwrite category04 assets.',
    assets: manifest
  };
  fs.writeFileSync(path.join(outRoot, 'manifest.json'), JSON.stringify(data, null, 2), 'utf8');
  console.log(JSON.stringify({
    output: outRoot,
    icons: iconAssets.length,
    backgrounds: bgAssets.length,
    manifest: path.join(outRoot, 'manifest.json')
  }, null, 2));
})();
