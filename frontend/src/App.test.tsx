import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "./App";
import { TRANSLATIONS } from "./i18n/translations";

describe("App (M0 shell)", () => {
  it("renders English by default and switches to Korean", () => {
    render(<App />);
    expect(screen.getByText(TRANSLATIONS.en.hardBlunder)).toBeInTheDocument();
    expect(screen.getByText(TRANSLATIONS.en.bestPlay)).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "한국어" }));
    expect(screen.getByText(TRANSLATIONS.ko.hardBlunder)).toBeInTheDocument();
    expect(screen.getByText(TRANSLATIONS.ko.bestPlay)).toBeInTheDocument();
  });

  it("maintains identical translation keys across EN and KO", () => {
    expect(Object.keys(TRANSLATIONS.en).sort()).toEqual(Object.keys(TRANSLATIONS.ko).sort());
  });
});
