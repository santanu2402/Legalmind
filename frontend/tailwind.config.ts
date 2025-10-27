import type { Config } from 'tailwindcss'

const config: Config = {
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        judicial: {
          50: '#f8f7f4',
          100: '#edeae3',
          200: '#dbd5c7',
          300: '#c4baa4',
          400: '#ac9d81',
          500: '#9a8768',
          600: '#8d7a5c',
          700: '#75644d',
          800: '#615343',
          900: '#504538',
        },
        courtroom: {
          wood: '#8B4513',
          marble: '#F5F5DC',
          gold: '#D4AF37',
          burgundy: '#800020',
        }
      },
      fontFamily: {
        serif: ['Georgia', 'Cambria', 'Times New Roman', 'serif'],
        legal: ['Garamond', 'Georgia', 'serif'],
      },
    },
  },
  plugins: [],
}
export default config
