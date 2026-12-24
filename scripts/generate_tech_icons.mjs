import { mkdirSync, writeFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as icons from 'simple-icons';

const groups = {
  languages: ['Languages', [
    ['C++', 'Cplusplus'], ['Python', 'Python'], ['Java', '', 'JV'], ['JavaScript', 'Javascript'],
    ['TypeScript', 'Typescript'], ['C', 'C'], ['Go', 'Go'],
  ]],
  frontend: ['Frontend', [
    ['React', 'React'], ['Next.js', 'Nextdotjs'], ['Tailwind CSS', 'Tailwindcss'], ['Redux', 'Redux'],
    ['Three.js', 'Threedotjs'], ['HTML', 'Html5'], ['CSS', 'Css'],
  ]],
  backend: ['Backend & Databases', [
    ['Node.js', 'Nodedotjs'], ['Express', 'Express'], ['FastAPI', 'Fastapi'],
    ['PostgreSQL', 'Postgresql'], ['SQLite', 'Sqlite'], ['MongoDB', 'Mongodb'],
    ['Firebase', 'Firebase'], ['Prisma', 'Prisma'], ['Redis', 'Redis'],
  ]],
  tools: ['Cloud, DevOps & Tooling', [
    ['Docker', 'Docker'], ['Vercel', 'Vercel'], ['GitHub Actions', 'Githubactions'],
    ['Git', 'Git'], ['GitHub', 'Github'], ['VS Code', '', 'VS'], ['Figma', 'Figma'], ['Postman', 'Postman'],
  ]],
};

const escape = (value) => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;');
const directory = new URL('../assets/tech/', import.meta.url);
mkdirSync(directory, { recursive: true });
const files = [];

const HEIGHT = 92;

// Print a sheet of stamps; a short last row is centered.
function sheet(technologies, columns, width, light) {
  const [ground, ink, gold, line] = light
    ? ['#E3EEDF', '#0A3622', '#7C5310', '#9DBFA5']
    : ['#0A2419', '#E3F1E2', '#E2B85F', '#2F6B4C'];
  const column = width / columns;
  // Two-word names break rather than shrink when their stamp is narrow.
  const wrap = (label) => (label.length * 8.1 > column - 12 ? label.split(' ') : [label]);
  const longest = Math.max(...technologies.flatMap(([label]) => wrap(label)).map((word) => word.length));
  const size = Math.min(15.5, (column - 16) / (longest * .5)).toFixed(1);
  const cells = technologies.map(([label, icon, monogram], index) => {
    const row = Math.floor(index / columns);
    const short = Math.min(columns, technologies.length - row * columns);
    const x = (index % columns + (columns - short) / 2) * column;
    const y = row * HEIGHT;
    const center = x + column / 2;
    const mark = monogram
      ? '<text x="' + center + '" y="' + (y + 42) + '" text-anchor="middle" fill="' + ink + '" font-size="34" data-face="serif">' + monogram + '</text>'
      : '<path d="' + icons['si' + icon].path + '" fill="' + ink + '" transform="translate(' + (center - 14.4) + ' ' + (y + 14) + ') scale(1.2)"/>';
    const words = wrap(label);
    const text = words.map((word, line) => '<text x="' + center + '" y="' + (y + (words.length > 1 ? 62 : 71) + line * 15)
      + '" text-anchor="middle" fill="' + ink + '" font-size="' + size + '" font-weight="600">' + escape(word) + '</text>').join('');
    return {
      holes: 'M' + x + ' ' + y + 'h' + column + 'M' + x + ' ' + (y + HEIGHT) + 'h' + column
        + 'M' + x + ' ' + y + 'v' + HEIGHT + 'M' + (x + column) + ' ' + y + 'v' + HEIGHT,
      stamp: '<rect x="' + x + '" y="' + y + '" width="' + column + '" height="' + HEIGHT + '" fill="' + ground + '"/>'
        + '<rect x="' + (x + 6) + '" y="' + (y + 6) + '" width="' + (column - 12) + '" height="' + (HEIGHT - 12) + '" fill="none" stroke="' + (index % 2 ? line : gold) + '"/>',
      art: mark + text,
    };
  });
  const height = Math.ceil(technologies.length / columns) * HEIGHT;
  return [height, '<defs><mask id="holes"><rect width="' + width + '" height="' + height + '" fill="#fff"/><path d="' + cells.map((cell) => cell.holes).join('')
    + '" stroke="#000" stroke-width="5.5" stroke-linecap="round" stroke-dasharray="0 9.2" fill="none"/></mask></defs>'
    + '<g mask="url(#holes)">' + cells.map((cell) => cell.stamp).join('') + '</g>' + cells.map((cell) => cell.art).join('\n')];
}

for (const [name, [title, technologies]] of Object.entries(groups)) {
  for (const light of [false, true]) {
    for (const mobile of [false, true]) {
      const width = mobile ? 420 : 760;
      const columns = mobile ? (technologies.length === 9 ? 3 : 4) : technologies.length;
      const [height, stamps] = sheet(technologies, columns, width, light);
      const path = new URL(name + (mobile ? '-mobile' : '') + (light ? '-light' : '') + '.svg', directory);
      const details = technologies.map(([label]) => label).join(', ');
      writeFileSync(path, '<svg xmlns="http://www.w3.org/2000/svg" width="' + width + '" height="' + height + '" viewBox="0 0 ' + width + ' ' + height
        + '" role="img" aria-labelledby="title description"><title id="title">' + escape(title) + '</title><desc id="description">' + escape(details) + '</desc>' + stamps + '</svg>');
      files.push(fileURLToPath(path));
    }
  }
}
const outline = fileURLToPath(new URL('./outline_cards.py', import.meta.url));
const result = spawnSync('python', [outline, ...files], { stdio: 'inherit' });
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;

