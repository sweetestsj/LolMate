import { Language, MatchReview, MinimapSide } from "./types";

export async function fetchDemoReview(
  lang: Language,
  minimapSide: MinimapSide
): Promise<MatchReview> {
  const params = new URLSearchParams({ lang, minimap_side: minimapSide });
  const response = await fetch(`/api/demo/review?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`Failed to load match review (${response.status})`);
  }
  return (await response.json()) as MatchReview;
}
