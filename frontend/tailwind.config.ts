import type { Config } from "tailwindcss";
import colors from "tailwindcss/colors";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          50: "#eef3f9",
          100: "#dce6f2",
          200: "#b8cde5",
          700: "#1e4f7a",
          800: "#132d4f",
          900: "#0b1e36",
          950: "#06111e",
        },
        teal: {
          ...colors.teal,
          50: "#eefbfa",
          500: "#0d9488",
          600: "#0f766e",
          700: "#115e59",
        },
        saffron: {
          ...colors.amber,
          100: "#fef3c7",
          500: "#d97706",
          600: "#b45309",
        },
      },
      fontFamily: {
        sans: [
          "Plus Jakarta Sans",
          "Inter",
          "Noto Sans Devanagari",
          "system-ui",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};

export default config;
