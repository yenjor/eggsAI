const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const outRoot = path.join(root, 'assets', 'generated', 'category04_nodes_v3');
const iconDir = path.join(outRoot, 'icons');
const bgDir = path.join(outRoot, 'backgrounds');
const previewDir = path.join(outRoot, 'preview');
const renderScale = 2;

for (const dir of [iconDir, bgDir, previewDir]) {
  fs.mkdirSync(dir, { recursive: true });
}

const defs = `
  <defs>
    <filter id="goldGlow" x="-90%" y="-90%" width="280%" height="280%">
      <feGaussianBlur stdDeviation="4.5" result="blur"/>
      <feColorMatrix in="blur" type="matrix" values="0 0 0 0 1 0 0 0 0 .65 0 0 0 0 .08 0 0 0 .95 0" result="gold"/>
      <feMerge><feMergeNode in="gold"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softGlow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feColorMatrix in="blur" type="matrix" values="0 0 0 0 .95 0 0 0 0 .78 0 0 0 0 .28 0 0 0 .6 0" result="warm"/>
      <feMerge><feMergeNode in="warm"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <radialGradient id="medallionFill" cx="42%" cy="30%" r="72%">
      <stop offset="0" stop-color="#836524"/>
      <stop offset=".35" stop-color="#302712"/>
      <stop offset=".76" stop-color="#141007"/>
      <stop offset="1" stop-color="#050401"/>
    </radialGradient>
    <radialGradient id="goldIcon" cx="35%" cy="25%" r="78%">
      <stop offset="0" stop-color="#fff2a4"/>
      <stop offset=".38" stop-color="#ffc845"/>
      <stop offset=".78" stop-color="#b06d06"/>
      <stop offset="1" stop-color="#5b3300"/>
    </radialGradient>
    <linearGradient id="ringGold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff0a4"/>
      <stop offset=".28" stop-color="#ffcf55"/>
      <stop offset=".62" stop-color="#a66b0a"/>
      <stop offset="1" stop-color="#ffd978"/>
    </linearGradient>
    <linearGradient id="cream" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#fff9d8"/>
      <stop offset=".6" stop-color="#f5d985"/>
      <stop offset="1" stop-color="#c08422"/>
    </linearGradient>
    <linearGradient id="orangeLiquid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#fff0a6"/>
      <stop offset=".36" stop-color="#ffc23b"/>
      <stop offset="1" stop-color="#df7910"/>
    </linearGradient>
    <radialGradient id="eggShell" cx="35%" cy="25%" r="75%">
      <stop offset="0" stop-color="#fff6d6"/>
      <stop offset=".58" stop-color="#e5c78f"/>
      <stop offset="1" stop-color="#9a6d39"/>
    </radialGradient>
  </defs>`;

function svg(width, height, body) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}">${defs}${body}</svg>`;
}

function medallion(cx = 128, cy = 128, r = 86) {
  return `
    <circle cx="${cx}" cy="${cy}" r="${r + 13}" fill="rgba(255,192,63,.16)" filter="url(#goldGlow)"/>
    <circle cx="${cx}" cy="${cy}" r="${r + 5}" fill="rgba(36,22,2,.55)" stroke="rgba(255,225,124,.55)" stroke-width="2"/>
    <circle cx="${cx}" cy="${cy}" r="${r}" fill="url(#medallionFill)" stroke="url(#ringGold)" stroke-width="7" filter="url(#goldGlow)"/>
    <circle cx="${cx}" cy="${cy}" r="${r - 12}" fill="none" stroke="rgba(255,230,143,.38)" stroke-width="1.6"/>
    <path d="M${cx - r * .58} ${cy - r * .72}c${r * .34}-${r * .22} ${r * .78}-${r * .28} ${r * 1.16}-.08" fill="none" stroke="rgba(255,245,186,.55)" stroke-width="2" stroke-linecap="round"/>
  `;
}

function highlight(x, y, rx, ry) {
  return `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#fff8d0" opacity=".85"/>`;
}

const iconAssets = [
  {
    file: 'cat04node-v3-liquid-egg.png',
    label: '液蛋节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <path d="M101 72h54v24c18 12 29 36 29 65 0 43-22 68-56 68s-56-25-56-68c0-29 11-53 29-65z" fill="rgba(255,246,188,.15)" stroke="#ffe7a3" stroke-width="7" stroke-linejoin="round" filter="url(#softGlow)"/>
      <rect x="102" y="45" width="52" height="34" rx="10" fill="#f4e5b5" stroke="#fff3bd" stroke-width="6"/>
      <path d="M78 153c16 15 36 16 58 5 18-9 32-8 46 5v43c-10 17-28 26-54 26-27 0-46-11-56-30v-42c2-5 4-7 6-7z" fill="url(#orangeLiquid)" opacity=".96"/>
      <ellipse cx="128" cy="152" rx="22" ry="34" fill="#fff4bd" opacity=".88"/>
      ${highlight(112, 92, 8, 12)}
    `)
  },
  {
    file: 'cat04node-v3-chicken-egg.png',
    label: '鸡蛋节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <path d="M124 174c-41 0-69-28-69-65 0-38 27-67 65-67 22 0 40 9 52 24 12-2 25 1 34 10 13 13 10 34-6 46 3 9 3 19 0 28-8 21-33 24-76 24z" fill="url(#goldIcon)" stroke="#ffe9a5" stroke-width="5" filter="url(#softGlow)"/>
      <path d="M87 178c-12 12-16 26-13 43M123 178v43M168 168c6 17 15 30 29 40" stroke="#ffe39c" stroke-width="9" stroke-linecap="round"/>
      <path d="M151 36l10 16 18-7-2 20 17 8-18 9-2 20-16-11-17 10 4-19-16-10 18-7z" fill="#f7961e" stroke="#ffd889" stroke-width="3"/>
      <circle cx="155" cy="88" r="7" fill="#281600"/>
      <path d="M185 102l36 12-34 16" fill="#ffb23e" stroke="#ffe19a" stroke-width="3" stroke-linejoin="round"/>
      ${highlight(91, 74, 12, 18)}
    `)
  },
  {
    file: 'cat04node-v3-duck-egg.png',
    label: '鸭蛋节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <path d="M71 154c11-49 54-78 103-63 27 8 44 28 47 54 5 46-42 75-98 69-31-3-50-23-52-60z" fill="url(#cream)" stroke="#fff1b6" stroke-width="5" filter="url(#softGlow)"/>
      <path d="M152 94c6-35 50-43 69-13 11 17 6 38-14 51" fill="none" stroke="#fff1b6" stroke-width="17" stroke-linecap="round"/>
      <path d="M211 90l38 8-37 20" fill="#ffb53f" stroke="#ffe19a" stroke-width="3" stroke-linejoin="round"/>
      <circle cx="195" cy="79" r="7" fill="#281600"/>
      <path d="M89 170c28 12 65 8 98-11" fill="none" stroke="rgba(117,70,12,.35)" stroke-width="4" stroke-linecap="round"/>
      ${highlight(101, 122, 12, 17)}
    `)
  },
  {
    file: 'cat04node-v3-goose-egg.png',
    label: '鹅蛋节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <path d="M72 161c18-50 65-66 110-42 34 18 43 54 22 78-24 27-92 20-130-4-13-8-14-21-2-32z" fill="url(#cream)" stroke="#fff1b6" stroke-width="5" filter="url(#softGlow)"/>
      <path d="M167 120c16-29 7-70-24-96" fill="none" stroke="#fff4c8" stroke-width="18" stroke-linecap="round"/>
      <path d="M139 24c28-12 60-2 75 22 12 21 4 43-13 57" fill="none" stroke="#fff4c8" stroke-width="17" stroke-linecap="round"/>
      <path d="M211 53l38 11-37 19" fill="#ffb23e" stroke="#ffe19a" stroke-width="3" stroke-linejoin="round"/>
      <circle cx="194" cy="47" r="7" fill="#281600"/>
      <path d="M92 171c34 18 74 21 110 6" fill="none" stroke="rgba(117,70,12,.28)" stroke-width="4" stroke-linecap="round"/>
    `)
  },
  {
    file: 'cat04node-v3-quail-eggs.png',
    label: '鹌鹑蛋节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <ellipse cx="91" cy="145" rx="35" ry="47" fill="url(#eggShell)" stroke="#fff0bf" stroke-width="4" filter="url(#softGlow)"/>
      <ellipse cx="137" cy="118" rx="37" ry="52" fill="url(#eggShell)" stroke="#fff0bf" stroke-width="4" filter="url(#softGlow)"/>
      <ellipse cx="164" cy="162" rx="33" ry="45" fill="url(#eggShell)" stroke="#fff0bf" stroke-width="4" filter="url(#softGlow)"/>
      <g fill="#755332" opacity=".9">
        <circle cx="83" cy="129" r="7"/><circle cx="102" cy="158" r="6"/><circle cx="129" cy="102" r="7"/>
        <circle cx="151" cy="134" r="6"/><circle cx="175" cy="154" r="7"/><circle cx="157" cy="184" r="6"/>
        <circle cx="119" cy="143" r="5"/><circle cx="143" cy="161" r="4"/>
      </g>
      ${highlight(76, 115, 8, 12)}
      ${highlight(123, 88, 8, 13)}
    `)
  },
  {
    file: 'cat04node-v3-egg-powder.png',
    label: '蛋粉节点图标',
    width: 256,
    height: 256,
    svg: svg(256, 256, `
      ${medallion()}
      <path d="M60 163h136c-5 39-31 62-68 62s-63-23-68-62z" fill="rgba(255,214,120,.42)" stroke="#fff0ad" stroke-width="6" filter="url(#softGlow)"/>
      <ellipse cx="128" cy="163" rx="70" ry="20" fill="#fff0b5" stroke="#ffe08a" stroke-width="5"/>
      <path d="M81 160c19-53 51-88 95-116 17 35 21 74 21 116z" fill="url(#goldIcon)" opacity=".98" filter="url(#softGlow)"/>
      <path d="M105 159c24-42 45-70 70-94" stroke="#fff6c9" stroke-width="4" opacity=".62" stroke-linecap="round"/>
      <path d="M68 175c33 17 83 20 123 2" fill="none" stroke="rgba(90,56,10,.38)" stroke-width="4"/>
    `)
  }
];

const bgAssets = [
  {
    file: 'cat04node-v3-bg-gold-medallion-empty.png',
    label: '空金色发光圆形节点底座',
    width: 256,
    height: 256,
    svg: svg(256, 256, `${medallion()}`)
  },
  {
    file: 'cat04node-v3-bg-orbit-arcs-transparent.png',
    label: '透明轨道弧线背景',
    width: 520,
    height: 320,
    svg: svg(520, 320, `
      <rect width="520" height="320" fill="transparent"/>
      <g fill="none" transform="translate(260 160)">
        <ellipse rx="245" ry="118" stroke="rgba(84,183,255,.28)" stroke-width="2"/>
        <ellipse rx="205" ry="94" stroke="rgba(84,183,255,.2)" stroke-width="1.5"/>
        <ellipse rx="258" ry="132" stroke="rgba(255,255,255,.52)" stroke-width="1.5" stroke-dasharray="8 10"/>
      </g>
      <path d="M260 160L62 238M260 160L425 54M260 160L472 164" stroke="rgba(255,190,60,.58)" stroke-width="2" filter="url(#goldGlow)"/>
    `)
  },
  {
    file: 'cat04node-v3-bg-dark-blue-tech-patch.png',
    label: '深蓝科技节点区域背景',
    width: 520,
    height: 320,
    svg: svg(520, 320, `
      <rect width="520" height="320" fill="#03122c"/>
      <radialGradient id="patchGlow" cx="50%" cy="48%" r="65%">
        <stop offset="0" stop-color="#073c80" stop-opacity=".58"/>
        <stop offset=".55" stop-color="#052150" stop-opacity=".5"/>
        <stop offset="1" stop-color="#020915" stop-opacity=".98"/>
      </radialGradient>
      <rect width="520" height="320" fill="url(#patchGlow)"/>
      <g stroke="#2bcaff" opacity=".2">
        <path d="M0 52h520M0 104h520M0 156h520M0 208h520M0 260h520"/>
        <path d="M58 0v320M116 0v320M174 0v320M232 0v320M290 0v320M348 0v320M406 0v320M464 0v320"/>
        <path d="M24 270L118 196 184 218 260 160 334 184 472 78"/>
      </g>
    `)
  }
];

function contactSheetSvg(items) {
  const cellW = 210;
  const cellH = 186;
  const cols = 3;
  const rows = Math.ceil(items.length / cols);
  const width = cols * cellW;
  const height = rows * cellH + 42;
  const cards = items.map((item, i) => {
    const x = (i % cols) * cellW;
    const y = Math.floor(i / cols) * cellH + 42;
    const src = `data:image/png;base64,${fs.readFileSync(path.join(outRoot, item.file)).toString('base64')}`;
    const name = item.file.split('/').pop();
    return `
      <g transform="translate(${x},${y})">
        <rect x="10" y="10" width="${cellW - 20}" height="${cellH - 20}" rx="8" fill="#061735" stroke="#1265a9"/>
        <image href="${src}" x="51" y="20" width="108" height="108" preserveAspectRatio="xMidYMid meet"/>
        <text x="${cellW / 2}" y="154" fill="#bff3ff" font-family="Arial" font-size="12" text-anchor="middle">${name}</text>
      </g>`;
  }).join('');
  return svg(width, height, `
    <rect width="${width}" height="${height}" fill="#010813"/>
    <text x="18" y="28" fill="#eafcff" font-family="Arial" font-size="18" font-weight="700">Category04 node icons v3 - transparent PNG</text>
    ${cards}
  `);
}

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

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ deviceScaleFactor: renderScale });

  const manifest = [];
  for (const asset of iconAssets) manifest.push(await renderSvg(page, asset, iconDir));
  for (const asset of bgAssets) manifest.push(await renderSvg(page, asset, bgDir));

  const sheetSvg = contactSheetSvg(manifest.filter((item) => item.type === 'icon-transparent-png'));
  const size = sheetSvg.match(/width="(\d+)" height="(\d+)"/);
  manifest.push(await renderSvg(page, {
    file: 'cat04node-v3-icon-contact-sheet.png',
    label: '节点图标预览图',
    width: Number(size[1]),
    height: Number(size[2]),
    svg: sheetSvg
  }, previewDir));

  await browser.close();

  fs.writeFileSync(path.join(outRoot, 'manifest.json'), JSON.stringify({
    generatedAt: new Date().toISOString(),
    sourceReferences: [
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-161cd3df-7268-45a6-8e30-4a5fd71304c7.png',
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-ea21fe54-8f8c-483e-8680-24d87f52a43e.png',
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-5d81b888-4e66-48ff-8945-2220aa222413.png',
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-8e504e37-d75c-44da-9c46-263d9b060e1e.png',
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-2b023d89-227c-4fc8-9989-d6f1c3d2859a.png',
      'C:/Users/yinjun/AppData/Local/Temp/codex-clipboard-635572a5-0116-4280-80cb-21ebbef4d37a.png'
    ],
    note: 'Focused v3 assets generated for the six category orbit node references. Icons are transparent PNG and use unique filenames.',
    assets: manifest
  }, null, 2), 'utf8');

  console.log(JSON.stringify({
    output: outRoot,
    icons: iconAssets.length,
    backgrounds: bgAssets.length,
    manifest: path.join(outRoot, 'manifest.json')
  }, null, 2));
})();
