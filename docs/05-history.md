# 05 · History and design decisions

Newest first. The commit hashes are on `main`.

## 17 Dec 2026 · Bear Trap teams

- Bear Trap colours (Adrian's request, same day): colour squares in the Legend for BT1 and BT2. Needed a production change, applied as migration `fox_map_bt_colors` from `supabase/fox-map-bt-colors.sql`: `fox_map.check_layout` accepts an optional `btColors` object with keys `1`/`2` and `#rrggbb` values (anything else still refused with 22023). Tested first on PGlite (`tools/test-map-db.mjs`), then checked live: the current map passes, a bad colour is refused, permissions unchanged.
- Actual map: each city can be assigned to Bear Trap 1 or 2 (Adrian: "indiquer quel joueur participe au BT1 et qui au BT2, avec différentes couleurs"). Details in 03-features (Layout planner). `tools/test-layout-map.cjs` checks the BT2 import from a layout code, the BT1 choice, the save in `cityDetails` and the reload.

## 17 Dec 2026 · Release handoff

The active repository is [fox-3685/fox-3685.github.io](https://github.com/fox-3685/fox-3685.github.io). GitHub Pages serves [the site](https://fox-3685.github.io/) from the root of `main`. This checkout uses `origin`. The release cache tag is `20261217-foundry-appearance`.

- **Foundry**. The text and JPEG follow the same assignments. See [Foundry planner](03-features.md#foundry-planner-r4-and-admin-only) and `phaseAssignments`, `assignmentLines`, `assignmentKey` and `planText` in `foundry.html`. Place players near an unlocked building. A single destination marked by a same-team Route arrow from a leader takes precedence over proximity. Attack arrows do not move an assignment. Check the notes for special tactics. Rebuild from map replaces manual text edits.
- **Storage**. The generator applies these rules to future plans for both legions. Plans and appearance preferences remain in the browser. Use Copy plan code before changing devices. This release makes no database changes.
- **Appearance**. Resources → Reference → Appearance settings controls the four Dashboard cards. Check the live sample, both endpoints and the saved setting after reload.
- **Regression checks**. Run `python tools/csp.py --check`, `node tools/test-free-income.cjs` and `python tools/smoke_test.py` at both widths. The Foundry fixture covers joint leaders, loot, relief, cross-team support and the phase with unchanged positions. After editing inline Foundry code, regenerate its script hash with `python tools/csp.py`.
- **Android**. The public download remains FOX Backpack 0.30. The separate 0.31 test build needs validation on real ranking screenshots and a build signed with the existing Android key before release. Its source archive includes its own handoff.

## 14 Dec 2026

- `b6cf7fd` switched Backpack projections and the SvS countdown to UTC. Today's edits change stock and projections immediately. Free / day uses completed days through yesterday and refreshes at 00:00 UTC or when the tab resumes.

## 11 Dec 2026

- `debf55f` updated the Fortress roster from the 100 ranking positions. `998bb8b` added the Max contribution option to award the per-player limit.

## 7 Dec 2026

- Performance audit (Adrian: "il semble un peu plus lent"). Measured on the live site: 28 scripts at the end of `index.html` downloaded strictly one after another (about 290 ms each from Mauritius), page ready after 9.1 s. All `<script src>` now carry `defer` (order kept, downloads in parallel): 3.0 s instead of 9.1 s under the same 280 ms latency. The tracker load had grown with the FC8 import (3,916 `pack_contents` rows, 8 sequential pages); `loadRows(table, orders)` reads the first page with the total and the others in parallel, and also pages `packs` and `user_packs` (708 rows each, close to Supabase's silent 1,000-row cap). The seven planner tiles and the Widgets icon were 1.1 to 1.8 MB PNGs shown at 64 to 85 px: resized to 256 / 192 px (about 12 MB to 0.65 MB). Left alone (no measurable effect at this volume): the Supabase advisor notes on `auth.uid()` in RLS policies and two unindexed foreign keys.
- Things to buy: "Best item" filter (Adrian's request). A select in the toolbar lists every item that is currently among the three best items of at least one pack (Adrian: "plutôt des 3 meilleurs items"), with the pack count; choosing one shows only the packs that have it in their top three (`calcPack` returns `top`, rows carry `data-top`; the 2nd and 3rd show under Best item as "Then …", `bestFilter` in `applyFilters`, folding ignored like a search). The list is rebuilt on each render because the best item depends on the member's targets; a choice that no longer applies goes back to "Any best item".
- Things to buy: "Reset all" button (Adrian's request). Two taps (shared `armed` helper with the Backpack reset). Sets every `user_packs.freq` of the member to 0 and records a snapshot; the free-income measure only counts pack deliveries on rises, so the drop does not inflate it. The Backpack is not touched.

## 6 Dec 2026

- Backpack: generic items are derived live. General Expert Sigils = Σ max(0, own-sigil target − own-sigil Have) over the Experts; Mythic Hero Shards = the same over the mythic heroes' own shards. Recomputed whenever a specific Have or Target changes (`syncGeneralTargets` in app.js). Before, the planner pushed General once and it never went down as Adrian entered own sigils. `tools/mock-supabase.js` has both generic items.
- Two sites, two repositories: Adrian uses https://fox-3685.github.io/ (repository `fox-3685/fox-3685.github.io`); the old `AdrianHuggett/fox-tracker` site only shows a link to it. They had diverged: the new repository carried Codex's Canyon, building-time and SvS Prep Guide work (9 commits since 7e0c770), the old one carried the security, e-mail, sync and Reset work. Merged (e803d81, conflicts were cache tags, the What's new list and the mount functions) and pushed to **both**, so the Reset button first looked missing on the site he actually uses. From now on push every release to `new` (remote of the working clone) and `origin`; verify on https://fox-3685.github.io/.

- Backpack: "Reset to 0" button in the toolbar (Adrian's request). Two taps (the first arms it for 5 s). It sets Have, Target and Free / day of every item to 0 and empties the Have values of the saved days (`stock_history.have = {}`), because the measured Free / day is computed from them and would otherwise keep projecting the old Backpack. Bought packs (`user_packs`) are untouched. The history rows stay (members have no DELETE right on `stock_history`), and no snapshot is taken at reset, so the next Have edit starts the measurement again; re-enter the values the same day to avoid a first-day rise counting as income.

## 3 Dec 2026

- Security audit (Adrian's request) and fixes. Found and confirmed by test: script injection through pasted codes. A layout code (Layout planner, open to every member) or a plan code (Foundry, Canyon) put unvalidated values into markup (`data-k`, SVG attributes); the pages run in same-origin iframes, so injected script could read the Supabase session. Fixed three ways: every code, account copy and browser copy is cleaned on load and import (`cleanEnts` / `cleanAls` / `cleanLocks` / `cleanGen` in `layout.html`, `cleanPlan` in `foundry.html` and `canyon.html`: real numbers, token-shaped ids and colours, text kept as text); the generator row escapes its key; and the four iframe pages carry a Content-Security-Policy that allows only their own inline script by hash (`tools/csp.py` rewrites the hashes, `tools/smoke_test.py` fails on a stale one), so injected markup could not run even if one gap remained. `index.html` got a subresource-integrity hash on the supabase-js script and `object-src 'none'; base-uri 'self'; form-action 'self'` (no script rule there: the private preview's `srcdoc` iframe inherits it).

- Same audit, database side (SQL in `supabase/security-hardening-2026-12-03.sql`, applied with Adrian's go-ahead): `anon` lost every right on the app tables and `profiles`; signed-in members lost TRUNCATE/REFERENCES/TRIGGER, and `wos_players` / `wos_sync_state` are read-only for them; `is_admin()` has a fixed `search_path` and is no longer callable by `anon`; `user_layouts.data` is capped at 2 MB. Checked afterwards: anonymous reads and RPC refused, signed-in app (dashboard, R4, members, layout) unaffected. **Left open, needing Adrian's decision**: open sign-up with auto-confirm lets any account read `wos_players` (names, power, city X:Y of FOX/NGT) and the R4 tables; the copied e-mails in `profiles` (27); leaked-password protection is a Pro-plan setting and the 6-character server minimum can only be raised in the dashboard (Authentication → Policies); `handle_new_user()` and `stock_history_trim()` stay executable by `anon` (trigger functions, no effect when called; left alone so sign-up cannot break); `pg_net` sits in the public schema (moving it could break the cron job).

- E-mail copies in `profiles` removed at Adrian's request: `touchProfile()` no longer sends the address, the 27 stored copies were set to null and the column UPDATE right was revoked (app cache `20261203-noemail`). Sign-up and sign-in are unaffected (they use Supabase Auth).

- `wos-sync` on-demand mode deployed (version 4) with Adrian's go-ahead. First live test from the site found that the browser call failed ("Failed to fetch"): the function did not answer the CORS preflight. Fixed (CORS headers + OPTIONS, `Access-Control-Allow-Origin: *` because identity is the Authorization header, not a cookie). Checked live with Adrian's session: FOX roster 98 members, positions read in batches; the API's 60 requests/minute limit is reached on a 98-member alliance, so the planner waits 20 s and continues (a full read of one alliance takes 1 to 2 minutes). Anonymous callers get `sign_in` (401), a malformed tag `bad_tag` (400).

## 11 Nov 2026

- Layout planner: the single "Place FOX + NGT cities from game" button became one Sync button per alliance (Adrian's request): each click asks whiteoutstats.com for that alliance right now through `wos-sync` (new on-demand mode, admins and R4 editors only because it spends his API quota), then places its cities. Works for any alliance of the state whose layout tag matches the game, e.g. WLD.
- whiteoutstats.com API (Adrian's request): the `wos-sync` Edge Function copies the FOX and NGT rosters and each member's map position into `wos_players` every few hours, with the API key kept as a function secret. Layout planner "Place FOX + NGT cities from game" puts their cities at the in-game positions; Fortress rewards "Update from game" adds missing FOX members and updates rank (R1–R5, Max kept) and power, without removing anyone (members no longer in FOX are listed). Positions are fetched per player because the roster has none, hence the batched cron instead of a button.
- Game names are decorated (×͜×LUNA×͜×, small capitals) while the Fortress list was typed from screenshots, so both buttons match names loosely: same player id, same name, or same folded name (NFKD, accents dropped, look-alike Greek/Cyrillic/stroked/small-capital letters mapped to Latin by `FOLD` so ΔĐŘɨΔŇ reads adrian, symbols dropped, case ignored) first for everyone, then one folded name containing the other (3+ letters, closest power wins). Matched members and cities take the in-game name; placeholder city names never match loosely.
- Fortress rewards: Power column in Members (432.6M / 1.25B, exact value on hover) and power next to the role in Distribution; both lists get "Sort by power" (strongest first). Power comes from the game sync or the built-in roster.
- Fortress rewards: after "Update from game", a "Remove the N members not in FOX" button (tap twice) deletes every member the roster did not match, excluded ones included, with their allocations (Adrian asked to keep only the in-game FOX list).
- Known renames (`RENAMED` in both files): Talie → Glitter Menace and SkyMnky → Hercutease. Adrian confirmed they changed names; the pairing comes from power growth since the 16 Oct roster (+18 % each, the other pairing would be +37 % / +2 %).
- Fortress rewards: R4 and R5 are roles again (Adrian), without any reward rule: roles R1–R5 share by contribution, only Max gets the per-player maximum. Members that the earlier change had turned from R4/R5 into Max get their R4/R5 back once (`restoreRanks()`, matched by name against the built-in leaders and roster; `rolesVersion: 2`). Members and Distribution each get "Sort by role" (Max, R5 … R1, then name) / "Sort by name", saved in the draft (`memberSort`, default role; `allocSort`, default name). The Distribution grid shows every member's role.
- Fortress rewards: the R4 and R5 roles are replaced by one role, Max, at Adrian's request (he wants to choose who gets the per-player maximum instead of tying it to rank). Roles are now R1, R2, R3 and Max; saved R4/R5 members (and the R4/R5 of the built-in roster) become Max on load (`normRole()`), so nobody loses the maximum silently.

## 10 Nov 2026

- Layout planner: globe buff, at Adrian's request (a globe city boosts the damage of the 8 cities around it; he wanted the buff's outline on the map). The zone is taken as the 3×3 city spots around the globe (6×6 tiles), since cities are 2×2.
- Layout planner: alliances are now a list per layout instead of fixed FOX / NGT / Other (Adrian wanted any alliance of the state, named by him, with flags that follow). Old layouts keep working: missing ids are added to the list on load.
- Layout planner layouts moved to the member's account (table `user_layouts`, SQL approved by Adrian and run from his dashboard session), at his request: he wants his layout on any device. The browser copy is uploaded the first time, so no existing layout is lost.
- Layout planner review: added a colour legend; phones get a one-row swipeable toolbar, a map sized by aspect ratio instead of `vh`, and an iframe that `mountLayout()` sizes to the planner page on screens ≤ 820px (one scroll instead of a scroll inside a scroll); the Generate text now describes spiral plus compaction; the "unlocked removed first" count no longer includes other-alliance flags, which Generate keeps.

## 2 Nov 2026

- Foundry planner: ported every Canyon planner change (Path/Dotted tools, arrow outline, white mask, movable notes box with the Arial export fix, wheel zoom and pan, 70 % rally leader markers, editable plan with the line-by-line phase split). Built by applying the same patch scripts to the Foundry page with the board height changed from 738 to 807. Default teams replaced with the 1 Nov Legion 1 split.

## 31 Oct 2026

- Canyon planner fix: the plan JPEG split the edited text on the exact PHASE headings, so rewording a heading (or typing TEAMS in a note) left that phase blank next to its map. The text is now split line by line: any short line starting "Phase 1/2/3" starts that phase, a line reading only "TEAMS" ends the phase text, and text above PHASE 2 counts as phase 1 when the PHASE 1 heading is gone.
- Canyon planner: the Create plan text is editable. The JPEG is rebuilt from the edited text 700 ms after typing stops (and before Save as JPEG if it is out of date). Edits are kept while the generated text is unchanged; Rebuild from map drops them. The JPEG splits the text per phase on the PHASE 1/2/3 headings and tolerates a missing heading.
- Canyon planner: mouse-wheel zoom towards the cursor (up to about 5.5×) by changing the SVG viewBox; pan with the right or middle mouse button; −, + and Fit buttons for touch screens. The view is per viewer, not part of the plan, and the Create plan JPEG always shows the whole board. The notes editor overlay follows the view.
- Canyon planner: rally leader markers drawn at 70 % (other players stay at 50 %).

## 30 Oct 2026

- Canyon planner fix: in the Create plan JPEG the notes box text ran past the box, because an SVG drawn as an image cannot use the web font (Barlow) and fell back to a wider font. The exported note now wraps and draws with Arial/Helvetica at 94 % of the width.
- Canyon planner: the phase notes box can be dragged with the Select tool (6-unit threshold; a tap still opens the editor). Its top-left corner is stored in the plan as `notePos` (shared by all phases, included in plan codes, undoable).
- Canyon planner: added Path (L) and Dotted (D) tools, polylines that end with an arrowhead (item type `path`, `style` solid or dotted, `points` list). Tap to add points; tap the last point again, double-click or press Enter to finish; Esc cancels. Every point is a drag handle when the path is selected; the label sits on the longest segment. Create plan treats a path like an arrow (start near a rally leader, target at its end).
- Canyon planner: arrows, paths and arrowheads get a thin dark outline (#0a131d, 1.5 units each side) so they stay visible on the light map.

## 29 Oct 2026

- Canyon planner: added a white layer over the map image with a "White mask" slider (0–90 %, default 30 %). The value is a per-viewer setting in `localStorage` (`fox-canyon-war-room-v1-mask`), not part of the plan, and the Create plan JPEG uses the current value.
- Added the Canyon planner to the Alliance tab for R4s and admins (`canyon.html` in an iframe). It is the Foundry planner's code with the Lost Canyon map: 94 buildings at the positions read from the WoSTools Canyon Clash Planner, chips drawn over the codes printed on the map, Fortresses closed until 20:00 and the Frozen Citadel until 40:00, and an "Our territory" button instead of "Swap sides". Plans use their own localStorage keys (`fox-canyon-war-room-v1-L1` / `-L2`).
- Added the Layout planner to the Alliance tab for every member (`layout.html` in an iframe, built and tuned with Adrian as a Claude artifact first, 25–29 Oct). Same pattern as the Foundry planner: self-contained, no Supabase. Each member's layout stays in their own browser under keys suffixed with their account id, so members never overwrite each other; a shared Supabase table can come later if the alliance wants one official layout.
- The generator went from rows, to a pinwheel spiral, to spiral plus compaction after Adrian showed by hand that sliding a group of cities one tile pushes the corner holes outward (closer cities, fewer banners).

## 26 Oct 2026

- Added the Foundry planner to the Alliance tab for R4s and admins (`foundry.html` in an iframe, built and tested as a Claude artifact first). Kept it self-contained to avoid CSS clashes with `style.css` and to keep `app.js` changes to the tab wiring only. Plans stay in each browser's localStorage; a shared Supabase table can come later if the R4s want one live plan.

## 16 Oct 2026

- Added each Hero Widget's generation beside its Backpack item name using the Widgets planner roster; item IDs and saved quantities are unchanged.
- Kept the page navigation for planners sticky below the header, including when the phone header hides during downward scrolling. The header height is measured so the bar does not overlap it when it returns.
- Corrected the Building planner's partial-level labels. An internal stage index of 33 is FC 6 · 3/5, so FC 6 · 3/5 → FC 7 sums only the final two stages (360 FC, 45 RFC). The prior `ceil(n/5)` label showed that index as FC 7 · 3/5, causing members to select an earlier index and see excess costs. Saved numeric stage indices are preserved; members should review any saved partial-level selections.

## 15 Oct 2026
- Replaced the Hero Gear planner tile's line icon with a transparent boot cutout from Adrian's screenshot, without the level badge or card background.
- Replaced the War Academy, Pets and Chief Gear planner tile line icons with transparent cutouts from Adrian's screenshots.
- Replaced the Experts planner tile's line icon with a transparent cluster of Adrian's three Expert portraits, without their frames or level labels.
- Replaced the Chief Charms planner tile's line icon with a transparent cluster of Adrian's three charm gems, arranged in a slight overlap.
- Replaced the Buildings planner tile's line icon with a transparent Furnace cutout from Adrian's screenshot, without its nameplate or background.
- Added a standalone Widgets planner tile for all 16 Gen 1–5 mythic heroes, with current and target levels, per-hero material costs, account save, and reviewed Backpack Target transfer. Source conventions are in `docs/widgets-notes.md`.

- Removed the Widgets section from the Hero Gear planner and excluded widget costs and points from its totals, while preserving saved legacy widget values.
- R4 task rows now highlight assignment gaps: red with no assigned R4, orange with one, and a numeric badge for both states.

## 14 Oct 2026

- Removed the unavailable Troops placeholder tile from All planners.
- Confirmed the existing Experts planner still uses the current WoSTools catalogue chunk and removed a duplicate disabled Experts tile from All planners.
- Pets planner prepared from WoSTools' public pet catalogue: all 14 pets, level and advancement costs, unlock warnings, material and Wild Mark SvS points, account plan save, and Backpack Target transfer. Source conventions and limits are recorded in `docs/pets-notes.md`.

## 6 Oct 2026

- **Experts planner** (cache tag `20261006-experts`): catalogue extracted from WoSTools, mockup validated by Adrian, General Expert Sigils target = what own sigils do not cover (his choice).

## 5 Oct 2026

- **SvS date editable by admins**: a date picker and Save on the Reference tab (admin only) calls `set_next_svs()`, then reads the date back before saying Saved. Front-end first built and tested, SQL run by Adrian before the deploy.
- **Backpack group names**: the Day number in a group name (e.g. `Speedups (Day 1)`) is hidden on display by a regex in `renderStock()`; the database still holds the full `user_items.grp`. Adrian asked for it because the Day split is now covered by the SvS prep guide, not by the tracker.
- **Languages**: Spanish, Turkish and Norwegian added through `i18n.js` and `i18n-data.js` (about 400 texts). Chosen over editing every string in `app.js`: it changes no app logic, falls back to English per text, and switches instantly. Item and building names stay English because data is joined by name; whether members play in English or in their own language is still to confirm with Adrian.
- **Steel icon**: `item-steel.png` (cut out of an in-game screenshot Adrian supplied, 128 px, transparent) added to `ITEM_ART` and to the War Academy materials list (it was `null` there).
- **Backpack export** (cache tag `20261005-export`): an Export chip on Backpack opens a full-screen sheet of small cards (game icon, Have in green or red, Target) drawn on a canvas and saved or copied as a PNG. Designed first as an Artifact mockup with Adrian: icon-led cards, no names, and every card visible on one phone screen.
- **Phone fix** (`bd2579e`): exchange rows now hide with their folded group. The phone rule for `tr.xch` beat `tr.hide`.


## 2 Oct 2026

- **Free/day counts only rises.** `recomputeFree()` summed first-vs-last snapshots, so any spending in the 90-day window (Adrian's General Speedups) pulled the net change to 0 and the rate showed 0.00. It now adds up the positive steps between consecutive snapshots, each with its own pack deliveries removed. Chosen by Adrian over a manual start date or a shorter window.
- `f73c1ea`, `97f2c28`, `6d3fcb2`: **R4 workload cards.** The "Tasks led / backing up" totals row (pairs like `11 / 6` running together, and hidden on phones) was replaced by one card per R4 under the table. Tapping a card filters to that R4.

## 29 Sep 2026

- `39cc1e8`, `a45f2d3`: **The weekly limit is the maximum enterable** for each gear exchange (it caps the quantity given). Adrian asked for it; whether the game caps given or received is still to confirm.

## 28 Sep 2026

- `6da72b4`, `5c66d34`: **Exchanges under six items** (Charm Guides/Designs both ways, the Design Plans / Polishing Solution / Hardened Alloy / Lunar Amber set). **Planned trades now move Have-based figures** (progress, Remaining, Dashboard) as well as Projected; an item in several exchanges sums them all. Adrian's requirement: "the progress bar must move too" and "Design Plans must capture every exchange".
- `ff614eb`, `1215997`, `0a8ae51`: first exchange (Charm Guides → Charm Designs, 2:1) and the new table `user_exchanges` (approved by Adrian).
- `63eccb1`, `4904b8c`, `c2b467e`: **password reset completion** plus the My password box. Before, the email link signed the member in but never asked for a new password.
- `20b0bc7`, `846bb2f`, `29cd549`: **emails removed from Members** (Adrian: keep them private). They are no longer even fetched.
- `cf02e8c`, `b5f8a81`, `e359b6f`: admin ▲▼ **reordering of R4 tasks** within a section.
- `6098ce2`, `53a2cd9`, `f6eb121`: R4 roles shown as **tick marks** instead of dots; the phone edit chips stopped overlapping (a 1% cell width bug).
- `2ccef75`, `cb953ab`, `e01f111`: **R4 editors.** Adrian names assistants on Members; they can only change ticks. This was designed as a server-side gate: the `r4_editor` column, `set_r4_editor()` (admin only) and `set_r4_role()` (admin or editor), while the table write policies stayed admin-only. Adrian explicitly wanted editors limited to ticks and himself as the only one able to appoint them.
- `bfd6917`, `0ee153a`: **the Members list stayed empty after a refresh.** `restoreTab()` clicked the Members tab before `checkAdmin()` had resolved, so `loadMembers()` saw `ADMIN = false`. Fixed by loading the list from inside `checkAdmin()` when the panel is open, rather than awaiting it (awaiting would have slowed every page load).

## 27 Sep 2026 (before this handoff series; edits made through the web editor)

- R4 roles tab added (tables `r4_members` and `r4_tasks`, seeded from the Leadership Roles sheet of the Excel workbook).
- **Measured Free/day** from `stock_history` snapshots (replacing the static estimate).
- **Packs are no longer counted twice**: "Bought" counts packs already bought, and their items are already inside Have.

## 19–23 Sep 2026

- Pack sections and groups made collapsible; Moonlight purchases counted in spending; the Moonlight Backpack group removed (the Moonlight script is now unused).
- Item emoji replaced by in-game artwork (38 icons); line endings normalised to LF with `.gitattributes`.
- Dashboard as the landing tab, member list with last seen, editable in-game name; phone layouts condensed.

## Older context

- The tracker started as an Excel workbook (`D:\WOS\SVS Tracking\SvS_Savings_Tracker.xlsx`: Backpack, Things to Buy, Pack Contents, Free Income, Leadership Roles). The site replaced it for members; the workbook is no longer synced.
- Pack values come from Torxim's WoS Corner at the state's settings (FC5-Gen5, SR 46, RSS 25), as credited in the footer.
- Until 28 Sep, every change was deployed by an AI agent driving GitHub's web editor in Adrian's browser (paste plus commit) and running SQL in the Supabase dashboard. Claude Code with a local clone replaces that.
