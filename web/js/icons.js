// Original 24 px line family, drawn for ThermoGuard-ZT.
const paths={
  overview:'M3 3h7v9H3zM14 3h7v5h-7zM3 16h7v5H3zM14 12h7v9h-7z',
  points:'M3 21h13M5 21V4q0-1 1-1h8q1 0 1 1v17M8 7h4m3 5h2q1 0 1 1v4a1.5 1.5 0 0 0 3 0V8l-3-3',
  compare:'M5 20V8m7 12V4m7 16v-9',
  events:'M3 11a9 9 0 1 1 1 5M3 5v6h6m3-4v5l4 2',
  analytics:'M2 12h5l3-9 4 18 3-9h5',
  integrity:'M12 2 4 5v6q0 7 8 11 8-4 8-11V5zM8 12l3 3 5-6',
  inspector:'M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0Zm-2 5 6 6',
  lab:'M8 3h8m-6 0v7l-6 9q-1 2 1 2h14q2 0 1-2l-6-9V3m-7 12h10',
  results:'M4 3v18h17M8 16l4-5 3 2 6-8',
  failures:'M11 4 2 20h20L13 4q-1-2-2 0Zm1 5v5m0 3v.3',
  sensitivity:'M3 6h5m4 0h9M3 18h10m4 0h4M8 4h4v4H8zM13 16h4v4h-4z',
  architecture:'M9 3h6v5H9zM3 16h6v5H3zM15 16h6v5h-6zM12 8v4H6v4m6-4h6v4',
  settings:'M4 5h10m4 0h2M4 12h2m4 0h10M4 19h10m4 0h2M14 3h4v4h-4zM6 10h4v4H6zM14 17h4v4h-4z',
  docs:'M4 3h11l5 5v13H4zM14 3v6h6M8 13h8m-8 4h6',
  pause:'M8 5v14m8-14v14',start:'M6 4v16l14-8z',
  reset:'M3 10a9 9 0 1 1 1 6M3 4v6h6',
  full:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5',
  theme:'M17 12a5 5 0 1 1-10 0 5 5 0 0 1 10 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1',
  menu:'M3 5h18M3 12h18M3 19h18', save:'M12 3v13m-5-5 5 5 5-5M4 17v4h16v-4',
  facility:'M3 21h18M5 21V3h10v18m0-13h4v13M9 7h2m-2 4h2m-2 4h2',
  ok:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM8 12l3 3 5-6',
  clock:'M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0ZM12 6v6l4 2'
};
export const icon=id=>`<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="${paths[id]}"/></svg>`;
