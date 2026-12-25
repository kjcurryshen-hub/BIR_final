// Drawings for dishes that have no photo yet: a plate, bowl or cup seen from above in the colours of the dish.
// They are only a stand-in, and every page that shows one labels it 「示意圖」.
const DishArt = (() => {
  // vessel, shape of the food, colour of the food, second colour, colour of the soup or drink
  const ART = {
    "bitter-melon-soup": "bowl slices #cfe08a #c98d6b #e9dfb4", "braised-beef-tendon": "plate cubes #7a3b1e #c9772f", "braised-chicken": "plate legs #8f4a1f #5d8f3a",
    "braised-tofu": "plate cubes #a8692f #6da544", "cold-tofu": "plate cubes #fbf4e2 #6da544", "congee-sweet-potato": "bowl cubes #eb8b2d #f6c26a #f7f1e1",
    "dan-bing": "plate slices #edc35c #6da544", "danzai-noodles": "bowl noodles #f0d28a #8b4a24 #c98f4b", "eggplant-basil": "plate sticks #6a3a78 #3d7f3a",
    "fish-ball-soup": "bowl balls #fbf6ea #6da544 #ece2bd", "fish-soup-rice-noodles": "bowl noodles #fbf6ea #b8c4c9 #ebe3c8", "four-herb-soup": "bowl balls #f3e6c8 #b98a5a #ded0a2",
    "fried-chicken-cutlet": "plate disc #c9802d #8a4d17", "fried-noodles": "plate noodles #d79a45 #6da544", "fried-oyster": "plate balls #d39a45 #3d7f3a",
    "fried-rice": "plate grains #f7dc8c #6da544", "fried-spring-roll": "plate sticks #cf8a33 #7fae4b", "fried-sweet-potato": "plate sticks #ec9a2f #c9702a",
    "fruit-tea": "cup slices #f39a2c #e0483e #e58a2e", "green-bean-soup": "bowl grains #6f8b3c #93a95a #b9b36a", "grilled-king-oyster": "plate slices #e6c793 #a8692f",
    "hot-sour-soup": "bowl noodles #f4e4b4 #3b3029 #a65a26", "loofah-clams": "plate slices #a9cc6e #d9c9a8", "meatball-soup-fish": "plate balls #e2b26a #f7ead0",
    "milk-tea": "cup none #c99a6b #c99a6b #c99a6b", "milkfish-soup": "bowl slices #dfe3e2 #6da544 #e8e4cf", "nougat": "plate cubes #fdf3df #b9803f",
    "oolong-tea": "cup none #c8862d #c8862d #c8862d", "oyster-sauce-lettuce": "plate leaves #7fb651 #b9d98a", "papaya-milk": "cup none #f2a765 #f2a765 #f2a765",
    "peanut-soup": "bowl balls #ecd3a0 #d3ab6b #f3e8cf", "pepper-steak": "plate disc #6b3a22 #2b211c", "pork-intestine-stir": "plate noodles #d8b98f #f0dc8a",
    "pork-knuckle-noodles": "bowl noodles #f6ead0 #9a5128 #b9743a", "pork-liver-soup": "bowl slices #8e5a4a #6da544 #d8c391", "potstickers": "plate legs #e9cf94 #b9742c",
    "radish-cake-steamed": "plate cubes #f4ead2 #c98d4b", "radish-pork-soup": "bowl cubes #f8f3e2 #c08a66 #e8dcb2", "rice-cake-turnip": "plate cubes #efdcb0 #b9742c",
    "rice-noodle-soup": "bowl noodles #fbf6ea #6da544 #dccb98", "rice-pudding-wagui": "bowl disc #efe0c2 #7a4526 #efe0c2", "roast-duck": "plate slices #9a431d #e2b48a",
    "rou-yuan": "bowl disc #ead9bd #d9542f #e07a4a", "salt-pepper-shrimp": "plate legs #e8703a #f2b48a", "salted-chicken": "plate slices #f0d9ae #6da544",
    "salty-crispy-chicken": "plate balls #c67a2a #3d7f3a", "sausage-sticky-rice": "plate sticks #a63e2a #f6ead0", "scallion-bun": "plate balls #fbf4e4 #6da544",
    "scallion-pancake": "plate wedges #e2b158 #6da544", "seaweed-egg-soup": "bowl leaves #3a4a3c #f3cf62 #dcd3a8", "seaweed-salad": "plate noodles #4d6b3a #d9542f",
    "shaobing-youtiao": "plate sticks #dba24c #f0d090", "shrimp-roll": "plate sticks #d0913a #7fae4b", "smoked-duck": "plate slices #7d2f24 #d9a06a",
    "spring-roll": "plate sticks #f8eed6 #7fae4b", "squid-thick-soup": "bowl slices #f3d9cb #6da544 #c98a4a", "stewed-pig-trotters": "plate cubes #96491f #c9772f",
    "sweet-potato-leaves": "plate leaves #3f8a3c #6da544", "sweet-rice-wine-egg": "bowl balls #fbf6ea #f3c64d #f1e8d2", "tempura-tianbula": "plate slices #cf9440 #9bc25a",
    "three-cup-squid": "plate slices #b4683a #3d7f3a", "tofu-pudding-salty": "bowl disc #fdf7e8 #8b4a24 #b9743a", "tremella-soup": "bowl leaves #fbf3dc #cf3b2a #f3e6bd",
    "waffle-taiwan": "plate wedges #d99a3f #b06f24", "wheel-cake": "plate balls #d08f3d #f1cf8c",
  };
  const SPOTS = [[100, 72], [132, 88], [128, 122], [98, 134], [68, 118], [72, 84], [101, 102]];

  function pieces(shape, main, second) {
    const colour = (i) => (i % 3 === 2 ? second : main);
    const each = (draw) => SPOTS.map(([x, y], i) => `<g transform="translate(${x} ${y}) rotate(${i * 47})" fill="${colour(i)}">${draw(i)}</g>`).join("");
    switch (shape) {
      case "balls": return each(() => '<circle r="16.5"/><path d="M-9-6A11 11 0 0 1 1-11" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".55"/>');
      case "cubes": return each(() => '<rect x="-15" y="-13" width="30" height="26" rx="4"/><path d="M-10-7H10" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".45"/>');
      case "slices": return each(() => '<ellipse rx="20" ry="12"/><ellipse rx="12" ry="5.5" fill="#fff" opacity=".28"/>');
      case "legs": return each(() => '<path d="M-20 5C-18-14 14-18 21 1C12-3-8-2-20 5Z"/>');
      case "leaves": return each(() => '<path d="M-23 0C-10-20 14-17 23 0C12 16-10 17-23 0Z"/><path d="M-17 0H17" stroke="#fff" stroke-width="2" opacity=".45"/>');
      case "sticks": return [-32, -11, 10, 31].map((y, i) => `<rect x="${58 + (i % 2) * 5}" y="${93 + y}" width="78" height="16" rx="8" fill="${colour(i)}" transform="rotate(-18 100 100)"/>`).join("");
      case "wedges": return Array.from({ length: 6 }, (_, i) => `<path d="M0 0L-23-46A52 52 0 0 1 23-46Z" transform="translate(100 100) rotate(${i * 60}) translate(0 -3)" fill="${main}"/>`).join("")
        + SPOTS.slice(0, 6).map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.6" fill="${second}"/>`).join("");
      case "disc": return `<circle cx="100" cy="100" r="45" fill="${main}"/>` + SPOTS.map(([x, y], i) => `<circle cx="${100 + (x - 100) * .75}" cy="${100 + (y - 100) * .75}" r="${i % 2 ? 6 : 8}" fill="${second}"/>`).join("");
      case "grains": return `<circle cx="100" cy="100" r="50" fill="${main}"/>` + Array.from({ length: 34 }, (_, i) => {
        const angle = i * 2.4; const far = 7.8 * Math.sqrt(i);
        return `<ellipse cx="${(100 + Math.cos(angle) * far).toFixed(1)}" cy="${(100 + Math.sin(angle) * far).toFixed(1)}" rx="5" ry="2.8" transform="rotate(${i * 40} ${(100 + Math.cos(angle) * far).toFixed(1)} ${(100 + Math.sin(angle) * far).toFixed(1)})" fill="${i % 4 ? "#fff" : second}" opacity="${i % 4 ? .5 : 1}"/>`;
      }).join("");
      case "noodles": return [0, 1, 2, 3, 4, 5, 6].map((i) => `<path d="M${58 + i * 2} ${72 + i * 9}C78 ${50 + i * 11} 116 ${96 + i * 6} ${142 - i * 2} ${70 + i * 9}" fill="none" stroke="${main}" stroke-width="7" stroke-linecap="round"/>`).join("")
        + SPOTS.slice(1, 5).map(([x, y], i) => `<ellipse cx="${x}" cy="${y}" rx="9" ry="5" transform="rotate(${i * 50} ${x} ${y})" fill="${second}"/>`).join("");
      default: return "";
    }
  }

  function svg(recipe) {
    const [vessel, shape, main, second, liquid] = (ART[recipe.id] || "plate slices #d39a45 #6da544").split(" ");
    let body;
    if (vessel === "cup") {
      body = `<path d="M62 46H138L128 164Q127 172 119 172H81Q73 172 72 164Z" fill="#fff" stroke="#c9d1cd" stroke-width="3"/><path d="M66 66H134L126 162Q125 167 119 167H81Q75 167 74 162Z" fill="${liquid}"/>
        ${shape === "slices" ? `<circle cx="88" cy="98" r="13" fill="${main}"/><circle cx="110" cy="124" r="13" fill="${second}"/><circle cx="90" cy="146" r="9" fill="${main}"/>` : ""}
        <path d="M104 160L116 22" stroke="#b8442f" stroke-width="7" stroke-linecap="round"/><rect x="56" y="40" width="88" height="10" rx="5" fill="#1b4c9b"/>`;
    } else {
      const inner = vessel === "bowl" ? `<circle cx="100" cy="100" r="67" fill="${liquid}"/>` : '<circle cx="100" cy="100" r="64" fill="#f3f1ea"/>';
      body = `<circle cx="100" cy="100" r="84" fill="#fff"/><circle cx="100" cy="100" r="76" fill="none" stroke="#1b4c9b" stroke-width="3.5" stroke-dasharray="9 5"/>${inner}${pieces(shape, main, second)}`;
    }
    return `<svg class="dish-art" viewBox="0 0 200 200" preserveAspectRatio="xMidYMid slice" role="img" aria-label="${recipe.title}（示意圖）"><rect width="200" height="200" fill="#dfe9e2"/>${body}</svg>`;
  }

  return { svg, ids: Object.keys(ART) };
})();
