// Where the stylesheets, fonts and licences of Basecoat are.
const STYLES = ['vega', 'nova', 'maia', 'lyra', 'mira', 'luma', 'sera', 'rhea'];

export const FONTS = {};
export const NOTICES = [
  { name: 'Basecoat', dir: 'basecoat-css', used: 'The stylesheets' },
  { name: 'Tailwind CSS', dir: 'tailwindcss', used: 'A part of the stylesheets of Basecoat' },
];

export async function sheets(read) {
  const { version } = JSON.parse(read('basecoat-css/package.json'));
  return STYLES.map((name) => ({
    name,
    title: `The style "${name}" of Basecoat ${version}`,
    css: { source: read(`basecoat-css/dist/basecoat-${name}.cdn.css`), dark: ['html.dark', '.dark'], light: [] },
  }));
}
