/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Ubuntu", "system-ui", "sans-serif"],
      },
      colors: {
        riwi: {
          spacecadet: "#181E4B",
          slateblue: "#6B5CFF",
          seasalt: "#F9FAFC",
          mint: "#5ACCA4",
          yellow: "#E6CA52",
          mauve: "#EAA2FC",
          tomato: "#FE654F",
          // Alias usados en los componentes
          purple: "#6B5CFF",
          ink: "#181E4B",
          teal: "#5ACCA4",
          coral: "#FE654F",
          pink: "#EAA2FC",
        },
      },
    },
  },
  plugins: [],
};
