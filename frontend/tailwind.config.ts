import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        atlas: {
          50: "#f0f4ff",
          100: "#dbe6ff",
          200: "#bccfff",
          300: "#8eadff",
          400: "#5b82ff",
          500: "#345aff",
          600: "#1e3df5",
          700: "#172ee1",
          800: "#1828b6",
          900: "#1a298f",
        },
      },
    },
  },
  plugins: [],
};

export default config;
