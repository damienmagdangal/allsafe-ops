// Original outline icons, drawn on a 24-unit grid.
const shapes = Object.freeze({
  dashboard: '<rect x="3" y="3" width="7" height="8" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="3" y="15" width="7" height="6" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/>',
  ticket: '<path d="M3 7h18v3a2 2 0 0 0 0 4v3H3v-3a2 2 0 0 0 0-4zm13 0v2m0 2v2m0 2v2"/>',
  server: '<rect x="3" y="3.5" width="18" height="7" rx="2"/><rect x="3" y="13.5" width="18" height="7" rx="2"/><path d="M6.5 7h.1m-.1 10h.1m6.4-10h4m-4 10h4"/>',
  book: '<path d="M12 6c-2-2-5.5-2.7-9-2v15c3.5-.7 7 0 9 2 2-2 5.5-2.7 9-2V4c-3.5-.7-7 0-9 2zm0 0v15"/>',
  roadmap: '<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3zm6-3v15m6-12v15"/>',
  board: '<rect x="3" y="3.5" width="18" height="17" rx="2"/><path d="M7 7v7m5-7v10m5-10v4"/>',
  mentor: '<path d="M4 14v-2a8 8 0 0 1 16 0v4c0 3-2 5-5 5h-2"/><rect x="3" y="11" width="4" height="6.5" rx="2"/><rect x="17" y="11" width="4" height="6.5" rx="2"/>',
  assessment: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 3h6v3H9zm-.5 11 2.5 2.5 4.5-5"/>',
  automation: '<path d="m14 2-10 12h7l-1 8 10-13h-7z"/>',
  plug: '<path d="m7 11 6 6m-6-6-2 2a4.3 4.3 0 0 0 6 6l2-2m-5 3-4 3m5-13 3-3m2 7 3-3m-2-6 3-3m1 7 3-3"/>',
  shield: '<path d="m12 2 8 3v6c0 5-3.2 8.5-8 11-4.8-2.5-8-6-8-11V5z"/><path d="m8.5 11.8 2.3 2.4 4.7-5"/>',
  settings: '<path d="M3 6h7m5 0h6M3 12h2m5 0h11M3 18h11m5 0h2"/><circle cx="12.5" cy="6" r="2.4"/><circle cx="7.5" cy="12" r="2.4"/><circle cx="16.5" cy="18" r="2.4"/>',
  activity: '<path d="M2 13h5l3-9 4 16 3-9 2 2h3"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 3"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 10h18"/>',
  check: '<path d="m4.5 12.5 5 5 10-11"/>',
  chart: '<path d="M4 3v17h17M8 16v-4m5 4V7m5 9v-7"/>',
  terminal: '<rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="m6.5 9 3 3-3 3m6.5 0h4"/>',
  file: '<path d="M5 3h9l5 5v13H5zm9 0v5h5M8 13h8m-8 4h5"/>',
  search: '<circle cx="10" cy="10" r="6.4"/><path d="m15 15 5.5 5.5"/>',
  layers: '<path d="m12 3 10 5-10 5L2 8zm-9 9 9 4.5 9-4.5M3 16.5l9 4.5 9-4.5"/>',
  inbox: '<path d="m3 13 3.5-8h11l3.5 8v6H3zm0 0h5l2 3h4l2-3h5"/>',
  info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.3"/>',
  alert: '<path d="m12 3 10 17H2zm0 6v5m0 2v.5"/>',
  user: '<circle cx="12" cy="8" r="3.4"/><path d="M5 20c0-4 2.5-6.3 7-6.3s7 2.3 7 6.3"/>',
  plus: '<path d="M12 4v16M4 12h16"/>',
  refresh: '<path d="M20 4v5h-5m-11 11v-5h5"/><path d="M19.5 8.7a8 8 0 0 0-14.7 1M4.5 15.3a8 8 0 0 0 14.7-1"/>',
  filter: '<path d="M3 4h18l-7 8v7l-4 2v-9z"/>',
  chevron: '<path d="m9 5 7 7-7 7"/>',
  lock: '<rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3m-4 4v3"/>',
  cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx=".6"/><path d="M9 3v3m6-3v3m-6 12v3m6-3v3M3 9h3m-3 6h3m12-6h3m-3 6h3"/>',
  play: '<path d="m7 4 13 8-13 8z"/>',
  pause: '<path d="M8 4v16m8-16v16"/>',
  menu: '<path d="M3 6h18M3 12h18M3 18h18"/>',
  network: '<rect x="8.5" y="2.5" width="7" height="5" rx=".7"/><path d="M12 7.5v5m-7 3v-3h14v3"/><rect x="2" y="16" width="6" height="5" rx=".7"/><rect x="16" y="16" width="6" height="5" rx=".7"/>',
  download: '<path d="M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4"/>',
  edit: '<path d="m4 16-1 5 5-1L20 8l-4-4L4 16zm9-9 4 4"/>',
  list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.1M3 12h.1M3 18h.1"/>',
  link: '<path d="m9 15 6-6m-4-2 2-2a4.3 4.3 0 0 1 6 6l-2 2m-4 4-2 2a4.3 4.3 0 0 1-6-6l2-2"/>',
});
const aliases = Object.freeze({
  operations:'dashboard', home:'dashboard', tickets:'ticket', desk:'ticket', lab:'server', labs:'server',
  knowledge:'book', kb:'book', learning:'roadmap', workboard:'board', kanban:'board', l2:'mentor',
  automations:'automation', integrations:'plug', admin:'shield', users:'user', health:'activity',
  progress:'chart', capacity:'cpu', history:'clock', bell:'alert', reports:'chart', docs:'file',
});
export function icon(name, size = 18) {
  const path = Object.hasOwn(shapes, name) ? shapes[name] : shapes[aliases[name]] || shapes.layers;
  const dimension = Number.isFinite(size) ? Math.min(64, Math.max(12, size)) : 18;
  return '<svg class="icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" width="'+dimension+'" height="'+dimension+'" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'+path+'</svg>';
}
