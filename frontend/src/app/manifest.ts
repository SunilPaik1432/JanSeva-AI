import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "JanSeva AI — Citizen Services Ecosystem",
    short_name: "JanSeva AI",
    description:
      "Independent citizen services platform for Indian government scheme discovery, eligibility screening, document preparation, and MSME planning.",
    start_url: "/",
    display: "standalone",
    background_color: "#0F2942",
    theme_color: "#0F2942",
    icons: [
      {
        src: "/icon.svg",
        sizes: "any",
        type: "image/svg+xml",
      },
    ],
  };
}
