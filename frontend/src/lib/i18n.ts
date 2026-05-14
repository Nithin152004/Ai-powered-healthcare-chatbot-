export type Lang = "en" | "es" | "hi";

const STRINGS: Record<Lang, Record<string, string>> = {
  en: {
    disclaimer:
      "This chatbot provides preliminary guidance and is not a replacement for professional medical consultation.",
    emergencyTitle: "Emergency guidance",
    chatPlaceholder: "Describe how you feel in your own words…",
  },
  es: {
    disclaimer:
      "Este asistente ofrece orientación preliminar y no sustituye la consulta médica profesional.",
    emergencyTitle: "Orientación de emergencia",
    chatPlaceholder: "Describe cómo te sientes con tus propias palabras…",
  },
  hi: {
    disclaimer:
      "यह चैटबॉट प्रारंभिक मार्गदर्शन देता है और पेशेवर चिकित्सा परामर्श का विकल्प नहीं है।",
    emergencyTitle: "आपातकालीन मार्गदर्शन",
    chatPlaceholder: "अपने शब्दों में बताएं कि आप कैसा महसूस कर रहे हैं…",
  },
};

export function t(lang: Lang, key: keyof (typeof STRINGS)["en"]) {
  return STRINGS[lang]?.[key] || STRINGS.en[key];
}
