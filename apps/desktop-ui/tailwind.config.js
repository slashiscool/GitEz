/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Custom colors for NotEz
        'notez': {
          'bg': '#0f0f0f',
          'card': '#1a1a1a',
          'border': '#2a2a2a',
          'accent': '#22c55e',
          'accent-dim': '#16a34a',
          'warning': '#f59e0b',
          'error': '#ef4444',
        }
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite',
      },
      keyframes: {
        glow: {
          '0%, 100%': {
            boxShadow: '0 0 5px rgba(34, 197, 94, 0.5), 0 0 10px rgba(34, 197, 94, 0.3)'
          },
          '50%': {
            boxShadow: '0 0 20px rgba(34, 197, 94, 0.8), 0 0 30px rgba(34, 197, 94, 0.4)'
          },
        }
      }
    },
  },
  plugins: [],
};
