/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          700: '#1E3A5F',
          800: '#162C49',
          900: '#0F1F35',
        },
      },
    },
  },
  plugins: [],
};
