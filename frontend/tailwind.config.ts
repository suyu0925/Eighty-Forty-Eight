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
        game: {
          bg: "#faf8ef",
          grid: "#bbada0",
          empty: "rgba(238, 228, 218, 0.35)",
        },
      },
    },
  },
  plugins: [],
};
export default config;
