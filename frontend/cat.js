// Anime-style cat mascot, drawn as inline SVG. Moods: idle, happy, thinking, confused.
let _catN = 0;
function catSVG(mood = "idle") {
  const id = "g" + (++_catN);
  const ink = "#2B2350";
  const eye = (cx, dx = 0, dy = 0) => `
    <ellipse cx="${cx}" cy="110" rx="16" ry="21" fill="${ink}"/>
    <ellipse cx="${cx + dx}" cy="${112 + dy}" rx="12" ry="17" fill="url(#${id})"/>
    <circle cx="${cx - 4 + dx}" cy="${100 + dy}" r="6" fill="#fff"/>
    <circle cx="${cx + 5 + dx}" cy="${120 + dy}" r="3" fill="#fff"/>`;
  let eyes, mouth, extra = "";
  if (mood === "happy") {
    eyes = `<path d="M52 114 Q66 94 80 114" stroke="${ink}" stroke-width="5.5" fill="none" stroke-linecap="round"/>
            <path d="M120 114 Q134 94 148 114" stroke="${ink}" stroke-width="5.5" fill="none" stroke-linecap="round"/>`;
    mouth = `<path d="M100 135 Q94 148 84 140 M100 135 Q106 148 116 140" stroke="${ink}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
  } else if (mood === "thinking") {
    eyes = `<g class="eyes">${eye(66, 4, -5)}${eye(134, 4, -5)}</g>`;
    mouth = `<path d="M92 141 Q100 137 108 141" stroke="${ink}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
    extra = `<g class="dots"><circle cx="164" cy="46" r="5" fill="#FF9DB8"/><circle cx="178" cy="34" r="7" fill="#FFC999"/><circle cx="196" cy="20" r="9" fill="#C9B8FF"/></g>`;
  } else if (mood === "confused") {
    eyes = `<g class="eyes"><circle cx="66" cy="110" r="17" fill="#fff" stroke="${ink}" stroke-width="4"/><circle cx="66" cy="110" r="5" fill="${ink}"/>
            <circle cx="134" cy="110" r="17" fill="#fff" stroke="${ink}" stroke-width="4"/><circle cx="134" cy="110" r="5" fill="${ink}"/></g>`;
    mouth = `<path d="M86 142 q7 -7 14 0 q7 7 14 0" stroke="${ink}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
    extra = `<path d="M168 62 q8 12 0 18 q-8 -6 0 -18z" fill="#9AD8FF" stroke="${ink}" stroke-width="2.5"/>`;
  } else {
    eyes = `<g class="eyes">${eye(66)}${eye(134)}</g>`;
    mouth = `<path d="M100 135 Q95 146 86 140 M100 135 Q105 146 114 140" stroke="${ink}" stroke-width="3.5" fill="none" stroke-linecap="round"/>`;
  }
  return `<svg class="cat cat-${mood}" viewBox="0 0 210 192" role="img" aria-label="Mochi the cat" xmlns="http://www.w3.org/2000/svg">
  <defs><radialGradient id="${id}" cx="40%" cy="30%" r="80%"><stop offset="0" stop-color="#E7DDFF"/><stop offset=".45" stop-color="#8D7BFF"/><stop offset="1" stop-color="#4B3FA8"/></radialGradient></defs>
  <g class="ear-l"><path d="M32 86 L42 20 Q44 12 52 17 L98 48 Z" fill="#FFF6EC" stroke="${ink}" stroke-width="4" stroke-linejoin="round"/><path d="M48 62 L52 36 L72 51 Z" fill="#FF9DB8"/></g>
  <g class="ear-r"><path d="M168 86 L158 20 Q156 12 148 17 L102 48 Z" fill="#FFF6EC" stroke="${ink}" stroke-width="4" stroke-linejoin="round"/><path d="M152 62 L148 36 L128 51 Z" fill="#FF9DB8"/></g>
  <ellipse cx="100" cy="108" rx="78" ry="64" fill="#FFF6EC" stroke="${ink}" stroke-width="4"/>
  <path d="M100 48 v15 M85 51 l4 12 M115 51 l-4 12" stroke="#F5A66B" stroke-width="5.5" stroke-linecap="round"/>
  ${eyes}
  <ellipse cx="42" cy="133" rx="12" ry="6.5" fill="#FF9DB8" opacity=".75"/><ellipse cx="158" cy="133" rx="12" ry="6.5" fill="#FF9DB8" opacity=".75"/>
  <path d="M93 127 h14 l-7 8 z" fill="#FF7FA1" stroke="${ink}" stroke-width="2" stroke-linejoin="round"/>
  ${mouth}
  <g stroke="${ink}" stroke-width="2.5" stroke-linecap="round"><path d="M28 124 L6 117"/><path d="M28 134 L6 138"/><path d="M172 124 L194 117"/><path d="M172 134 L194 138"/></g>
  <path d="M60 164 Q100 188 140 164" stroke="#FF9DB8" stroke-width="9" fill="none" stroke-linecap="round"/>
  <circle cx="100" cy="177" r="8" fill="#FFE8A3" stroke="${ink}" stroke-width="3"/><path d="M96 177 h8" stroke="${ink}" stroke-width="2"/>
  ${extra}
</svg>`;
}
