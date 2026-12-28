// Original waterfront illustration. A fixed seed keeps the windows in place on redraw.
export function skyline() {
  let seed = 739;
  const random = (n) =>
    Math.floor(((seed = (seed * 16807) % 2147483647) / 2147483647) * n);
  function blocks(y, low, span, color, lit) {
    let city = "";
    for (let x = 0; x < 850; ) {
      const w = 14 + random(35),
        h = low + random(span);
      const top = y - h;
      city += `<g fill="${color}"><rect x="${x}" y="${top}" width="${w}" height="${h}"/><rect x="${x + 4}" y="${top - 5}" width="${w - 11}" height="6"/><rect x="${x}" y="${top}" width="${w}" height="${h}" fill="url(#windows)" opacity="${lit}"/>`;
      if (random(2))
        city += `<path stroke="${color}" d="M${x + 6} ${top}v-16"/><circle cx="${x + 6}" cy="${top - 16}" r="1" fill="#ffaca2"/>`;
      city += "</g>";
      x += w + random(5);
    }
    return city;
  }
  return `<svg class="waterfront" viewBox="0 0 840 250" preserveAspectRatio="xMaxYMid slice" aria-hidden="true">
  <defs>
    <linearGradient id="dusk" x2="0" y2="1"><stop stop-color="#151736"/><stop offset=".41" stop-color="#654995"/><stop offset=".67" stop-color="#ea9097"/><stop offset=".84" stop-color="#403469"/><stop offset="1" stop-color="#17152e"/></linearGradient>
    <linearGradient id="sunset" x2="0" y2="1"><stop stop-color="#ffdeaf"/><stop offset="1" stop-color="#fc8996"/></linearGradient>
    <linearGradient id="office"><stop stop-color="#1c1739"/><stop offset="1" stop-color="#36366e"/></linearGradient>
    <pattern id="windows" width="23" height="29" patternUnits="userSpaceOnUse"><path stroke="#92afff" stroke-width="1.2" d="M0 1h12m5 0h3M8 6h8M2 11h3m8 0h6M8 16h3m5 0h5M2 21h8M14 26h6"/><path stroke="#ffb896" stroke-width="1.4" d="M2 6h3M10 21h6M7 26h3M8 11h3M16 6h3"/></pattern>
    <pattern id="slats" width="4" height="5" patternUnits="userSpaceOnUse"><path stroke="#12132d" d="M0 0h4"/></pattern>
    <radialGradient id="haze"><stop stop-color="#ff9565" stop-opacity=".7"/><stop offset="1" stop-color="#f85a95" stop-opacity="0"/></radialGradient>
  </defs>
  <rect width="840" height="250" fill="url(#dusk)"/>
  <ellipse cx="524" cy="123" rx="210" ry="166" fill="url(#haze)"/>
  <circle cx="524" cy="123" r="51" fill="url(#sunset)"/>
  <path fill="#c386bc" opacity=".55" d="M425 103l95-2 39 1 62 3-115-1zM448 114l66-1 44 2h-105zM577 77l59-4 24 1 57-2-56 5z"/>
  <g fill="#f5deed">${Array.from({ length: 52 }, () => `<circle cx="${random(840)}" cy="${random(100)}" r=".65"/>`).join("")}</g>
  <path fill="#554678" d="M0 121l295 19 116-35 71 37 75-14 95-31 58 11 87-32 48 15v98H0z"/>
  ${blocks(182, 18, 48, "#483c77", 0.16)}
  ${blocks(191, 29, 76, "#282751", 0.36)}
  <g fill="#181931"><path d="M376 187V76l18-10v117M397 187V63l12-8v132M747 191V79l8-17h15l8 17v112Z"/><path fill="url(#windows)" d="M376 187V76l18-10v117M747 191V79l8-17h15l8 17v112Z"/></g>
  <g transform="translate(610 0)">
    <path fill="#11112c" d="M-17 194V82l12-6V49l16-13h32l17 12v37l12 4v105Z"/>
    <path stroke="#e8c7ff" d="M20 42V14m8 26V24"/><circle cx="20" cy="14" r="2" fill="#ff94ae"/>
    <path fill="url(#office)" d="M-4 50l44-10v146H-4z"/><path fill="url(#windows)" d="M0 79h39v102H0zM45 74h10v107H45z"/>
    <path fill="url(#slats)" d="M-10 76h79v112h-79z"/>
    <path fill="none" stroke="#aeabff" d="M-4 179V50l44-10v137M60 84l11 5v102"/>
    <path fill="#c0bbff" d="M9 70l9-16 9 16h-5l-4-8-4 8zm7 0 2-4 2 4z"/>
    <path stroke="#fa95c5" d="M-8 87v60m54-83v16M-2 52l41-9"/>
  </g>
  ${blocks(200, 17, 47, "#11132f", 0.68)}
  <path fill="#12142b" d="M0 199h840v8H0z"/>
  <path stroke="#f6ae89" stroke-dasharray="1 4 11 6 1 3" d="M0 201h840"/>
  ${Array.from({ length: 90 }, () => `<path stroke="${random(2) ? "#a293fb" : "#ffb39d"}" opacity=".4" d="M${250 + random(590)} ${207 + random(43)}h${3 + random(21)}"/>`).join("")}
  <path fill="#101123" d="M0 175l95 2 138 17 128 11 76 12 45 19 45 6 60 8H0zM840 194l-81 23-55 24-80 9h216z"/>
  <path fill="none" stroke="#8c8dd2" opacity=".6" d="M840 204l-92 24-24 13-38 9m154-37-80 21-20 12-11 4"/>
  </svg>`;
}
