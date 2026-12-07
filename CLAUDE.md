# Notes for Claude sessions

- Neelville (src/reels/Island.jsx, src/reels/islandKit.js, scripts/island.mjs): Neel's standing rule is that everything on the island is extremely detailed: houses, railings, streets, everything. New pieces go in islandKit.js as merged, vertex-coloured geometry so detail stays cheap to render.
- Follower requests for their lot go in data/island.json under "requests" as {user, items, business}.
- No repeats: one lot per follower. A second request from someone who already has a lot is skipped (enforced in scripts/island.mjs).
- Since Nov 10 2026: two reels a day, all written by code. Morning (part 1) is the next clip from data/clips.json if any, else the country ring race (scripts/race.mjs, data/race.json). Stickman mindset reels are paused since Nov 29 2026 ("paused": true in data/mindset.json; Neel deleted one and asked to stop them); evening (part 2) is Neelville. Explainer scripts are parked in archive/explainers; the weekly writer task is paused. A queue/DATE.json file overrides that day's morning reel.
- Stadium marble race (Neelville, from Day 10): people who comment RACE go in data/island.json "racers" (usernames). Each episode races up to 8 of them on a track into the stadium (src/reels/marbleSim.mjs) and removes them from the list; winners are logged in "races".
- Neelville extras: "residents" in data/island.json = follower usernames (from Neel's follower-list screenshots) shown on the plain houses; {park: true} requests build a big follower park on an amenity plot; the 60-follower amenity is a secret 'mystery' until Neel picks it (set "mystery" to an amenity type). No burger joint.

- Since Nov 25 2026: hashtags are ON (daily.mjs adds a few per style; clips carry their own). Slots are chosen for India: part 1 at 3 ET (1:30 PM IST), part 2 at 10 ET (8:30 PM IST). Morning reel = the next ready-made animation clip from data/clips.json (clips/*.mp4: stick-figure, low-poly, 3D cartoon made with the animation skills), then the race/mindset alternation when the clips run out. Neelville no longer posts automatically: only when Neel asks (trigger part=2).
- Heroes for Hire voices: always clone voice/refs (see voice/refs/README.md), never the text-description voice, so voices don't drift.
- Heroes for Hire posts use exactly these hashtags (Neel, Dec 7 2026): #animation #animefans #animeedit #robloxanimation #robloxstory #superhero #reelsinstagram #animereels #storytime #3danimation #powerscaling
- Render long episodes with .github/workflows/render.yml (10 pieces at once on GitHub, ~30 min) instead of locally.
