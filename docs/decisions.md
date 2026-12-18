# Step 1 data decisions (30 raw rows -> 26 properties)

| Decision | Rule | Confidence |
|---|---|---|
| Merge variants | Same product under several names or environments becomes one property: JioHotstar, ZEE5, JioTV+, Aaj Tak (app + aajtak.in). Raw rows are kept in `row_map.csv`. | High |
| Reach of merged rows | Largest component, because the same users appear in several environments. This is a lower bound; the true union lies between the largest row and the sum. | Medium |
| CPM of merged rows | Reach-weighted average of the component CPMs. | Medium |
| CPM outliers | Per type, modified z-score on median and MAD, threshold 2.5 (if MAD = 0, flag values more than 25% from the median). Flagged values are capped at the fence; the original is kept. Flagged: Samsung TV Plus 330 -> 276 and Plex 265 -> 248. | Medium |
| India status | India = Indian brand or India-specific service. Global = global service sold in India. Unverified = no public India evidence found. Global and Unverified are hidden by default in the UI and can be shown with a toggle. | Plex, Viki: High. Others: Low to Medium |
| Reach figures | Not verified against SimilarWeb or company reports. Coolita (2.0M) equals devices shipped, so MAU is probably overstated. Xiaomi TV+ and MovieArk have unusually precise counts. | Low |

Hidden by default (8): DramaBox, Viki, Plex, TCL Channel (Global); Soda Reels, Fun Drama, MovieArk, BrowseHere (Unverified).
