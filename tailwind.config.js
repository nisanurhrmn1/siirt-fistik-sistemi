// Panelin Tailwind ayarı (önceden index.html içinde tarayıcıda çalışan Play CDN'deydi).
// Derleme: npm run derle:css → app/static/css/tailwind.css (depoya eklenir).
/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./app/templates/**/*.html', './app/static/js/app.js'],

      darkMode: 'class',
      theme: {
        extend: {
          // Kurumsal tema: derin fıstık ağacı yeşili (#1E4620) + olgun kabuk/kehribar vurgu + soğuk gri metin.
          // Hazır ölçekler (emerald, teal, lime, stone) bu palete yeniden tanımlanır; şablonlardaki sınıflar değişmeden uyar.
          colors: {
            emerald: { 50: '#f0fdf4', 100: '#dcfce7', 200: '#bbf7d0', 300: '#86efac', 400: '#4ade80',
                       500: '#16a34a', 600: '#15803d', 700: '#14532d', 800: '#14532d', 900: '#0f291e', 950: '#052e16' },
            fistik:  { 50: '#f0fdf4', 100: '#dcfce7', 200: '#bbf7d0', 300: '#86efac', 400: '#4ade80',
                       500: '#15803d', 600: '#166534', 700: '#14532d', 800: '#14532d', 900: '#052e16' },
            teal:    { 50: '#f0fdfa', 100: '#ccfbf1', 200: '#99f6e4', 300: '#5eead4', 400: '#2dd4bf',
                       500: '#0d9488', 600: '#0f766e', 700: '#115e59', 800: '#134e4a', 900: '#042f2e', 950: '#042f2e' },
            lime:    { 50: '#f7fee7', 100: '#ecfccb', 200: '#d9f99d', 300: '#bef264', 400: '#a3e635',
                       500: '#65a30d', 600: '#4d7c0f', 700: '#3f6212', 800: '#365314', 900: '#1a2e05', 950: '#1a2e05' },
            stone:   { 50: '#f8fafc', 100: '#f1f5f9', 200: '#e2e8f0', 300: '#cbd5e1', 400: '#94a3b8',
                       500: '#64748b', 600: '#475569', 700: '#334155', 800: '#1e293b', 900: '#0f172a', 950: '#020617' },
            kabuk:   { 50: '#fffbeb', 100: '#fef3c7', 200: '#fde68a', 500: '#b45309', 700: '#92400e' },
          },
          fontFamily: { sans: ['Inter', 'ui-sans-serif', 'system-ui', 'Segoe UI', 'sans-serif'] },
        },
      },
};
