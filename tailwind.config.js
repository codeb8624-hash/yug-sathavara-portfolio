/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './work/**/*.html', './resume.html', './404.html'],
  theme: {
    extend: {
      colors: {
        paper: '#F6F5F0',
        surface: '#EFECE4',
        ink: '#121212',
        ash: '#575652',
        hairline: '#DCDAD2',
        vermilion: '#E63900',
        vermilionDark: '#C23000',
        amber: '#FFB27A',
        sage: '#1B6B4A',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        sans: ['"Plus Jakarta Sans"', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
};
