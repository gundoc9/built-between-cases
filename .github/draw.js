// The syringe drawing shared by the link card (og.html) and the Home Screen icon (icon.html): the same pencil and
// crayon as the tray on the page, here in chalk on the dark tray. pictures.py sends the areas in page order,
// each with its count and its label colour, so nothing about the areas is repeated in this file.
const SW = 354;
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const sizeOf = n => n >= 10 ? 46 : n >= 7 ? 40 : n >= 4 ? 34 : n >= 3 ? 30 : n >= 2 ? 28 : 26;  // the more tools, the bigger the syringe
const BARREL = {46: 250, 40: 242, 34: 232, 30: 224, 28: 218, 26: 206};
const DEFS = `<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>`
  + [[1, 5, 9, .045, 2], [2, 12, 18, .05, 2.1], [3, 23, 27, .04, 1.9]].map(([i, a, b, f, sc]) => `<filter id="pencil${i}" x="-6%" y="-45%" width="112%" height="190%"><feTurbulence type="fractalNoise" baseFrequency="${f}" numOctaves="2" seed="${a}" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="${sc}" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency="1.25" numOctaves="2" seed="${b}" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.7 2.32" result="m"/><feComposite in="d" in2="m" operator="in"/></filter>`).join('')
  + `<filter id="crayon" x="-3%" y="-12%" width="106%" height="124%"><feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="4" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/><feTurbulence type="fractalNoise" baseFrequency="0.05 1.05" numOctaves="2" seed="21" result="g"/><feColorMatrix in="g" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -2.5 2.2" result="m"/><feComposite in="d" in2="m" operator="in"/></filter>`
  + `<pattern id="stripes" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="12" height="12" fill="#fff"/><rect width="6" height="12" fill="#FF5A4F"/></pattern></defs></svg>`;
const DRAW_CSS = `:root{--paper:#10241F;--ink:#ECE9DE;--ink-2:#A9B9B1;--barrel:#1C3A32;--label-base:.86;--grain:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .93 0 0 0 0 .91 0 0 0 0 .87 0 0 0 .075 0'/></filter><rect width='180' height='180' filter='url(%23n)'/></svg>")}
.lab-t{font-family:"Sofia Sans Condensed","Arial Narrow",Arial,sans-serif;font-weight:750;fill:#0b0b0b}.pen-t{font-family:"Caveat","Sofia Sans",sans-serif;font-weight:600;fill:#142C80}
.ln{fill:none;stroke:var(--ink);stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}.fi{fill:var(--ink);stroke:var(--ink);stroke-width:.8;stroke-linejoin:round}.tk{stroke:var(--ink);stroke-width:1.15;stroke-linecap:round;fill:none}
.lb{fill:none;stroke:var(--ink);stroke-width:1.05}.body{fill:var(--barrel)}.ht{stroke:var(--ink);stroke-width:1;stroke-linecap:round;opacity:.5;fill:none}.lbase{opacity:var(--label-base)}svg{display:block;overflow:visible}`;
// one labelled syringe; i is the area's place in the list, which fixes its small wobble so the drawing never changes between runs
function syringe(i, name, n, col, yTop){
  let s = (i + 3) * 7919; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647; rnd(); rnd();
  const H = sizeOf(n), cy = yTop + H / 2, Lb = BARREL[H];
  const Lp = 22 + Math.round(rnd() * 18), total = 5 + Lp + 5.5 + Lb + 25;
  const x0 = 10 + Math.round(rnd() * Math.max(0, SW - total - 20));
  const xf = x0 + 5 + Lp, xb = xf + 5.5, xe = xb + Lb;
  const rot = +(rnd() * 2.4 - 1.2).toFixed(2);
  const fs = H >= 40 ? 18 : H >= 34 ? 17 : H >= 30 ? 16 : 15;
  const lx = xb + 9, lw = Lb - 32, ly = yTop + 3.5, lh = H - 7, rod = Math.max(7, H * .26);
  const f = 1 + (i + 4) % 3, f2 = 1 + (i + 5) % 3, stripe = col === 'stripe';
  const barrel = `M${xb} ${yTop} H${xe - 5} Q${xe} ${yTop} ${xe} ${yTop + 5} V${yTop + H - 5} Q${xe} ${yTop + H} ${xe - 5} ${yTop + H} H${xb} Z`;
  let ticks = ''; for (let x = xe - 19, k = 0; x < xe - 4; x += 4.6, k++) ticks += `M${x.toFixed(1)} ${yTop + 1.2} v${k % 2 ? 4 : 7}`;
  let g = `<g transform="rotate(${rot} ${x0 + total / 2} ${cy})"><path class="body" d="${barrel}"/><g filter="url(#pencil${f})">`
    + `<rect class="fi" x="${x0}" y="${(cy - H * .44).toFixed(1)}" width="5" height="${(H * .88).toFixed(1)}" rx="2.2"/>`
    + `<path class="ln" d="M${x0 + 5} ${(cy - rod / 2).toFixed(1)} H${xb + 8} M${x0 + 5} ${(cy + rod / 2).toFixed(1)} H${xb + 8}"/>`
    + `<rect class="fi" x="${xf}" y="${yTop - 6}" width="5.5" height="${H + 12}" rx="2.4"/><path class="ln" d="${barrel}"/>`
    + `<path class="ln" d="M${xe} ${cy - 5} L${xe + 6} ${cy - 3.2} H${xe + 13} M${xe} ${cy + 5} L${xe + 6} ${cy + 3.2} H${xe + 13}"/>`
    + `<rect class="fi" x="${xe + 12.5}" y="${cy - 5.5}" width="11" height="11" rx="2.6"/><path class="tk" d="${ticks}"/></g>`
    + `<path class="ln" d="${barrel}" filter="url(#pencil${f2})" opacity=".42" transform="translate(.8 -.7)"/>`;
  const fill = stripe ? 'url(#stripes)' : col;
  g += `<rect class="lbase" x="${lx}" y="${ly}" width="${lw}" height="${lh}" fill="${stripe ? '#fff' : fill}"/><g filter="url(#crayon)"><rect x="${lx}" y="${ly}" width="${lw}" height="${lh}" fill="${fill}"/></g>`;
  if (stripe) g += `<rect x="${lx + 6}" y="${ly + 3.5}" width="${lw - 12}" height="${lh - 7}" fill="#fff"/>`;
  g += `<rect class="lb" x="${lx}" y="${ly}" width="${lw}" height="${lh}" filter="url(#pencil${f2})"/>`;
  const pad = stripe ? 11 : 8, ps = H >= 34 ? 25 : 22;
  g += `<text class="lab-t" x="${lx + pad}" y="${(cy + fs * .34).toFixed(1)}" font-size="${fs}">${esc(name)}</text>`;
  g += `<text class="pen-t" x="${lx + lw - pad - 1}" y="${(cy + ps * .3).toFixed(1)}" font-size="${ps}" text-anchor="end" transform="rotate(${(rnd() * 8 - 4).toFixed(1)} ${lx + lw - 16} ${cy})">${n}</text>`;
  return {svg: g + '</g>', H};
}
// the tray: areas is [[name, count, label colour], ...] in page order
function trayMarkup(areas){
  let y = 21, body = '';
  areas.forEach(([name, n, col], i) => { const o = syringe(i, name, n, col, y); body += o.svg; y += o.H + 14; });
  const TH = y + 4; let hatch = '';
  for (let x = 16; x < SW - 8; x += 7) hatch += `M${x} 11.5 l-4.5 5`;
  for (let yy = 22; yy < TH - 16; yy += 7) hatch += `M3.5 ${yy} l4.5 -4`;
  return {TH, svg: `<svg viewBox="-8 0 ${SW + 16} ${TH}"><g filter="url(#pencil1)"><rect class="ln" x="-5" y="3" width="${SW + 10}" height="${TH - 6}" rx="17" style="stroke-width:2"/><rect class="ln" x="1" y="9" width="${SW - 2}" height="${TH - 18}" rx="12" style="stroke-width:1.2"/><path class="ht" d="${hatch}"/></g>${body}</svg>`};
}
