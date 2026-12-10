import { mkdirSync, writeFileSync } from 'node:fs';
import * as icons from 'simple-icons';

const groups = {
  languages: ['Languages', [
    ['C++', 'Cplusplus'], ['Python', 'Python'], ['Java', null, 'JV'],
    ['JavaScript', 'Javascript'], ['TypeScript', 'Typescript'], ['C', 'C'], ['Go', 'Go'],
  ]],
  frontend: ['Frontend', [
    ['React', 'React'], ['Next.js', 'Nextdotjs'], ['Tailwind CSS', 'Tailwindcss'],
    ['Redux', 'Redux'], ['Three.js', 'Threedotjs'], ['HTML', 'Html5'], ['CSS', 'Css'],
  ]],
  backend: ['Backend & Databases', [
    ['Node.js', 'Nodedotjs'], ['Express', 'Express'], ['FastAPI', 'Fastapi'],
    ['PostgreSQL', 'Postgresql'], ['MongoDB', 'Mongodb'], ['SQLite', 'Sqlite'],
    ['Firebase', 'Firebase'], ['Prisma', 'Prisma'], ['Redis', 'Redis'],
  ]],
  tools: ['Cloud, DevOps & Tooling', [
    ['Docker', 'Docker'], ['Vercel', 'Vercel'], ['GitHub Actions', 'Githubactions'],
    ['Git', 'Git'], ['GitHub', 'Github'], ['VS Code', null, 'VS'],
    ['Figma', 'Figma'], ['Postman', 'Postman'],
  ]],
};

const escape = (value) => value.replaceAll('&', '&amp;').replaceAll('<', '&lt;');
const directory = new URL('../assets/tech/', import.meta.url);
mkdirSync(directory, { recursive: true });

for (const [file, [title, technologies]] of Object.entries(groups)) {
  const height = 8 + Math.ceil(technologies.length / 3) * 61;
  const chips = technologies.map(([label, icon, monogram], index) => {
    const x = 8 + (index % 3) * 251;
    const y = 5 + Math.floor(index / 3) * 61;
    const mark = icon
      ? `<path d="${icons[`si${icon}`].path}" fill="#8FA39A" transform="translate(14 15)"/>`
      : `<text x="14" y="34" fill="#8FA39A" font-size="17">${monogram}</text>`;
    return `  <g transform="translate(${x} ${y})">
    <rect width="242" height="54" rx="8" fill="#0B120E" stroke="#B08D57"/>
    ${mark}
    <text x="52" y="34" fill="#2FBF71" font-size="20" font-weight="700">${escape(label)}</text>
  </g>`;
  }).join('\n');
  const document = `<svg xmlns="http://www.w3.org/2000/svg" width="760" height="${height}" viewBox="0 0 760 ${height}" role="img" aria-labelledby="title description" font-family="Consolas, Liberation Mono, monospace">
  <title id="title">${escape(title)}</title>
  <desc id="description">${escape(technologies.map(([label]) => label).join(', '))}</desc>
${chips}
</svg>
`;
  writeFileSync(new URL(`${file}.svg`, directory), document);
}
