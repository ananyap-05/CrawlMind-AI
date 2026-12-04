/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        background: '#0B0F19',
        surface: '#111827',
        surfaceBorder: '#1F2937',
        surfaceHover: '#1E293B',
        accentViolet: '#8B5CF6',
        accentVioletDark: '#7C3AED',
        accentCyan: '#06B6D4',
        accentTeal: '#14B8A6',
      },
      animation: {
        'pulse-fast': 'pulse 1s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      }
    },
  },
  plugins: [],
}
