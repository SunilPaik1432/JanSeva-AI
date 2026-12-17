import { describe, it, expect } from "vitest";
import { t, TRANSLATIONS, SUPPORTED_LANG_CODES, getTextDirection } from "./i18n";

describe("JanSeva AI i18n translations (English + 22 Scheduled Indian Languages)", () => {
  it("supports English plus all 22 scheduled Indian languages cleanly", () => {
    expect(t("en", "disclaimer")).toContain("independent informational platform");
    expect(t("hi", "disclaimer")).toContain("स्वतंत्र सूचना मंच");
    expect(t("mr", "disclaimer")).toContain("स्वतंत्र माहिती व्यासपीठ");
    expect(t("ur", "brand")).toBe("جن سیوا AI");
    expect(Object.keys(TRANSLATIONS).length).toBe(23);
    expect(SUPPORTED_LANG_CODES.length).toBe(23);
  });

  it("applies RTL direction for Urdu and Kashmiri and LTR otherwise", () => {
    expect(getTextDirection("ur")).toBe("rtl");
    expect(getTextDirection("ks")).toBe("rtl");
    expect(getTextDirection("sd")).toBe("rtl");
    expect(getTextDirection("hi")).toBe("ltr");
    expect(getTextDirection("en")).toBe("ltr");
  });

  it("uses expanded regional translations and falls back to English for untranslated keys", () => {
    expect(t("gu", "disclaimer")).toContain("સ્વતંત્ર માહિતી મંચ");
    expect(t("gu", "settings_title")).toContain("ગોપનીયતા");
    for (const lang of SUPPORTED_LANG_CODES) {
      for (const key of Object.keys(TRANSLATIONS.en)) {
        expect(TRANSLATIONS[lang][key]?.trim(), lang + "/" + key).toBeTruthy();
      }
    }
    expect(t("hi", "nonexistent_key_xyz")).toBe("nonexistent_key_xyz");
  });
});
