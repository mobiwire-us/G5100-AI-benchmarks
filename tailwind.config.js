/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  safelist: [
    'from-lime-200', 'to-emerald-400',
    'from-emerald-100', 'to-teal-300',
    'from-green-100', 'to-lime-300',
    'from-teal-100', 'to-green-300',
  ],
  theme: {
    extend: {
      colors: {
        brand: {
          lime: '#7ED321',
          green: '#4CAF50',
          deep: '#2E7D32',
          soft: '#A5D06A',
          ink: '#1B2A1A',
          mist: '#F7FBF4',
        },
      },
      fontFamily: {
        sans: ['Poppins', 'ui-sans-serif', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 18px 45px -25px rgba(27, 42, 26, 0.35)',
        glow: '0 0 0 1px rgba(126, 211, 33, 0.22), 0 16px 36px -22px rgba(76, 175, 80, 0.5)',
      },
      borderRadius: {
        '4xl': '2rem',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translate3d(0,0,0) scale(1)' },
          '50%': { transform: 'translate3d(0,-18px,0) scale(1.05)' },
        },
        pulseRing: {
          '0%': { transform: 'scale(1)', opacity: '0.7' },
          '70%, 100%': { transform: 'scale(2.4)', opacity: '0' },
        },
      },
      animation: {
        float: 'float 9s ease-in-out infinite',
        'pulse-ring': 'pulseRing 3s ease-out infinite',
      },
    },
  },
  plugins: [require('tailwindcss-animate')],
}
