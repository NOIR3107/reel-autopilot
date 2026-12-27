// Runs every hour. At today's time slot it renders today's script from queue/ and posts it. At most once a day.
import fs from 'node:fs';
import {ROOT, eastern, slotFor, loadState, loadPosts, write, sh, gitCommit, ig, read} from './lib.mjs';
import {validate} from './validate.mjs';
import {episode} from './island.mjs';
import {swarm} from './swarm.mjs';
import {hookTest} from './hooktest.mjs';
import {mindset} from './mindset.mjs';

const DRY = process.env.DRY_RUN === '1'; // render only: no git, no Instagram
const FORCE = process.env.FORCE === '1'; // manual "Run workflow" button: ignore the time slot
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const now = eastern();
const state = loadState();
const posts = loadPosts();
state.start ??= now.date;
// Two reels a day: part 1 at the day's slot (queue/DATE.json), part 2 five hours later (queue/DATE-2.json, or the
// Neelville episode). Busy days add queue/DATE-3.json to DATE-5.json; then the five go out at 9, 12, 15, 18 and 21 ET.
const doneWith = (n) => { const t = posts.filter((p) => p.date === now.date && (p.part ?? 1) === n);
  return t.some((p) => ['posted', 'skipped', 'held'].includes(p.status)) || t.filter((p) => p.status === 'failed').length >= 2; };
const day = process.env.DATE || now.date;
const fileFor = (n) => `queue/${day}${n > 1 ? '-' + n : ''}.json`;
const extra = [3, 4, 5, 6, 7, 8, 9].filter((n) => fs.existsSync(fileFor(n)));
// Part 1 (morning) is a queued script if there is one, otherwise a reel written by code (the ring race);
// part 2 (evening) is the Neelville episode.
// Mornings alternate by date: the "Who wins?" swarm battle one day, a mindset reel the next (battle when those run out).
// Dec 8 2026: the battle replaced the country ring race (closed; scripts/race.mjs kept but unused).
// Ready-made animation clips (stick-figure, low-poly, 3D cartoon) go first; data/clips.json holds them and `next` counts the ones used.
const clips = (st) => { const c = st.clips?.[st.next ?? 0]; return c && {script: {style: 'clip', topic: c.topic, hook: c.hook, caption: c.caption, file: c.file}, next: {...st, next: (st.next ?? 0) + 1}}; };
const MORNING = {clip: 'data/clips.json', swarm: 'data/swarm.json', mindset: 'data/mindset.json'}, WRITERS = {clip: clips, swarm, mindset};
const odd = Math.round(Date.parse(day) / 864e5) % 2 === 0; // Nov 10 2026 (first day) is a race day
const morningStyle = (clips(read(MORNING.clip, {})) ? 'clip' : odd && fs.existsSync(`${ROOT}${MORNING.mindset}`) && !read(MORNING.mindset, {}).paused && mindset(read(MORNING.mindset, {})) ? 'mindset' : fs.existsSync(`${ROOT}${MORNING.swarm}`) ? 'swarm' : null);
// Neelville (the island) no longer posts by itself (Nov 25 2026): only on request (PART=2 / trigger/post-now with part=2), or when queue/DATE-2.json exists.
// Two clips a day (Nov 26 2026): while the pool has clips left, part 2 (8:30 PM IST) is the next clip too, unless Neelville was asked for by hand (PART=2).
const clipLeft = !!clips(read(MORNING.clip, {}));
const parts = [...(fs.existsSync(fileFor(1)) || morningStyle ? [1] : []), ...(fs.existsSync(fileFor(2)) || clipLeft ? [2] : []), ...extra];
const s0 = slotFor(now.date, state);
// India first: 3 ET = 1:30 PM IST and 10 ET = 8:30 PM IST (Nov 25 2026: the strongest hours for Indian reach)
// an extra reel with its own slot (the 10 AM IST story reel, slot 23.5) leaves the usual two times alone
const slots = extra.some((n) => read(fileFor(n), {}).slot == null) ? [9, 12, 15, 18, 21] : [3, 10];
const slotOf = (n) => read(fileFor(n), {}).slot ?? slots[Math.min(n, slots.length) - 1]; // earliest first, so a later reel never blocks a trial reel queued before it
const part = DRY ? 1 : process.env.PART ? Number(process.env.PART) : parts.filter((n) => !doneWith(n) && !read(fileFor(n), {}).hold).sort((a, b) => slotOf(a) - slotOf(b))[0] ?? 0; // PART: post that one now (manual); a reel on hold is passed over, so it never blocks the later ones
const queueFile = fileFor(part || 1);
// slot follows the part number, so the island keeps its evening time; a queued script can set its own "slot" (US Eastern hour, 23.5 = 11:30 PM = 10 AM IST in winter)
const slot = slotOf(part || 1);

let stop = null;
if (!part) stop = 'all of today\'s reels are done';
else if (!FORCE && !DRY && now.hour + now.minute / 60 < slot) stop = `not time yet (reel ${part} at ${slot}:00 ET, now ${now.hour}:00 ET)`;
// With no evening script, the evening reel is that day's Neelville episode (written from data/island.json).
const clipSecond = part === 2 && !process.env.PART && !fs.existsSync(queueFile) && clipLeft;
const island = part === 2 && !fs.existsSync(queueFile) && !clipSecond && fs.existsSync(`${ROOT}data/island.json`);
if (!stop && part === 2 && !fs.existsSync(queueFile) && !island && !clipSecond) stop = 'no second reel today';
if (stop) {
  console.log(stop);
  process.exit(0);
}

// Hashtags (on since Nov 25 2026): a few that fit the reel, added unless the caption already has some.
const TAGS = {island: '#neelville #3danimation #satisfying #citybuilder #reels', race: '#escapethering #countries #marblerace #satisfying #reels', mindset: '#motivation #mindset #discipline #selfimprovement #reels', swarm: '#whowins #simulation #animation #rockpaperscissors #reels'};
const withTags = (sc) => (/#\w/.test(sc.caption) || !TAGS[sc.style] ? sc.caption : `${sc.caption}\n\n${TAGS[sc.style]}`);

async function publish(file, fields) {
  const {user_id} = await ig('/me', {params: {fields: 'user_id'}});
  const sha = sh('git', ['rev-parse', 'HEAD']).trim();
  const repo = process.env.GITHUB_REPOSITORY;
  // Instagram fetches the video itself. jsDelivr serves it as video/mp4; GitHub raw is the fallback.
  const urls = [`https://cdn.jsdelivr.net/gh/${repo}@${sha}/${file}`, `https://raw.githubusercontent.com/${repo}/${sha}/${file}`];
  for (const video_url of urls) {
    const {id} = await ig(`/${user_id}/media`, {method: 'POST', params: {video_url, ...fields}});
    let status = 'IN_PROGRESS';
    for (let i = 0; i < 20 && status === 'IN_PROGRESS'; i++) {
      await sleep(30_000);
      status = (await ig(`/${id}`, {params: {fields: 'status_code'}})).status_code;
    }
    console.log(`${video_url} -> ${status}`);
    if (status === 'FINISHED') return (await ig(`/${user_id}/media_publish`, {method: 'POST', params: {creation_id: id}})).id;
  }
  throw new Error('Instagram could not process the video from any link');
}

// Makes the sound for scripts whose timing depends on the script; the others use a fixed track in public/.
function soundtrack(script) {
  if (script.style === 'kinetic') sh('python3', ['tools/kinetic_sound.py', 'public/kinetic-sound.wav', queueFile]);
  if (script.style === 'race') sh('python3', ['tools/race_sound.py', queueFile, 'public/race-sound.wav']);
  if (script.style === 'swarm') sh('python3', ['tools/swarm_sound.py', queueFile, 'public/swarm-sound.wav']);
  if (script.style === 'mike') sh('python3', ['tools/mike_sound.py', queueFile, 'public/mike-sound.wav']);
}

if ((part === 1 && !fs.existsSync(queueFile) && morningStyle) || clipSecond) {
  const style = clipSecond ? 'clip' : morningStyle;
  const {script: ep, next} = WRITERS[style](read(MORNING[style], {}));
  write(queueFile, {...ep, date: day, next});
}
if (island) {
  const {followers_count} = await ig('/me', {params: {fields: 'followers_count'}});
  const {script: ep, next} = episode(read('data/island.json', {}), followers_count);
  write(queueFile, {...ep, date: day, next});
}
const script = read(queueFile, null);
if (script?.hold) { console.log('script on hold (being finished by hand)'); process.exit(0); } // a hold beats FORCE too: the morning backup job must never post what Neel has not approved
const entry = {date: now.date, part, slot, hour: now.hour, status: script ? 'failed' : 'skipped'};
posts.push(entry);
if (!script) {
  // Logged once as skipped (no hourly retries, no red run); the weekly report shows it.
  console.log(`no script for today: ${queueFile} is missing. The weekly writer may not have run.`);
  if (!DRY) { write('data/posts.json', posts); write('data/state.json', state); gitCommit(`log ${now.date}: skipped`, ['data']); }
  process.exit(0);
}
try {
  const problems = ['island', 'race', 'mindset', 'clip', 'swarm'].includes(script.style) ? [] : validate(script); // island episodes are written by code, not by hand
  if (problems.length) throw new Error(`today's script fails the checks:\n- ${problems.join('\n- ')}`);
  Object.assign(entry, {style: script.style, trade: script.trade, topic: script.topic, hook: script.hook, formula: script.hook_formula, caption: script.caption});

  if (script.style !== 'clip') soundtrack(script);
  const tmp = fs.mkdtempSync('/tmp/reel-');
  // Rotate the explainer look and colours so back-to-back reels never look the same (2 full-screen, 1 classic).
  const n = posts.filter((p) => p.status === 'posted').length;
  const look = script.style === 'explainer' ? {look: ['c', 'c', 'b'][n % 3], theme: n % 5} : {};
  fs.writeFileSync(`${tmp}/props.json`, JSON.stringify({...script.props, ...look, music: true}));
  // Story reels: the voiceover sets each scene's length, so the sound tool writes the props.
  // Human-sounding voice (Chatterbox, in the host's voice) when the ticker has it installed; Kokoro otherwise.
  const voDir = `public/vo/${queueFile.split('/').pop().slice(0, -5)}`;
  if (['explainer', 'survival', 'island', 'blueprint'].includes(script.style) && !fs.existsSync(`${voDir}/00.wav`) && process.env.CHATTERBOX === '1') {
    try { sh('python3', ['tools/chatter_vo.py', queueFile], {stdio: 'inherit'}); } catch { console.log('human voice failed, using the standard voice'); fs.rmSync(voDir, {recursive: true, force: true}); }
  }
  if (['story', 'explainer', 'survival', 'island', 'mindset', 'blueprint'].includes(script.style)) sh('python3', ['tools/story_sound.py', queueFile, `${tmp}/props.json`], {stdio: 'inherit'});
  // story_sound rewrites the props from the script, so put the rotated look back on top
  fs.writeFileSync(`${tmp}/props.json`, JSON.stringify({...JSON.parse(fs.readFileSync(`${tmp}/props.json`, 'utf8')), ...look}));
  const browser = process.env.BROWSER ? [`--browser-executable=${process.env.BROWSER}`] : [];
  // 'angle' draws 2D cards cleanly; 'swangle' (software 3D) garbles some 2D transforms but is the safe bet for the island.
  const render = (gl) => sh('npx', ['remotion', 'render', 'src/index.jsx', script.style, `${tmp}/raw.mp4`, `--props=${tmp}/props.json`, `--gl=${gl}`, ...browser], {stdio: 'inherit'});
  if (script.style === 'clip') fs.copyFileSync(`${ROOT}${script.file}`, `${tmp}/raw.mp4`); // already rendered
  else try { render(script.style === 'island' ? 'swangle' : 'angle'); } catch { console.log('render failed, retrying with software 3D'); render('swangle'); }
  entry.file = `media/${now.date}${part > 1 ? '-' + part : ''}.mp4`;
  // The ad is designed at 36s and played 1.2x to land on 30s. Then re-encode to Instagram's spec:
  // standard-range 4:2:0 H.264, AAC 48 kHz, index at the front.
  const speed = script.style === 'ad' ? ['-filter_complex', '[0:v]setpts=PTS/1.2[v];[0:a]atempo=1.2[a]', '-map', '[v]', '-map', '[a]', '-r', '30'] : [];
  // Ready-made clips are already in that format: they go up untouched, a second squeeze only blurs them (Neel, Dec 24 2026).
  if (script.style === 'clip') fs.copyFileSync(`${tmp}/raw.mp4`, entry.file);
  else sh('ffmpeg', ['-y', '-v', 'error', '-i', `${tmp}/raw.mp4`, ...speed, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-crf', '16', '-maxrate', '16M', '-bufsize', '32M', '-preset', 'medium',
    '-c:a', 'aac', '-ar', '48000', '-b:a', '192k', '-movflags', '+faststart', entry.file]);
  entry.seconds = Number(sh('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', entry.file]).trim());

  // Nothing goes out unless its first 5 seconds score 90+ (Neel, Dec 23 2026). Held reels stay in the queue to be fixed.
  entry.hook_test = hookTest(script, entry.file);
  console.log(`hook test: ${entry.hook_test.score}/100`, entry.hook_test.fixes.join('; '));

  if (DRY) entry.status = 'dry-run';
  // hook_waived in a queue file: Neel said yes to that one reel despite its score
  else if (!entry.hook_test.pass && script.hook_waived !== true) { entry.status = 'held'; fs.rmSync(entry.file, {force: true}); }
  else {
    // Claim the slot first: the ticker and a post-now push can both reach this point for the same reel (Dec 10 2026 it
    // went out twice). If another run already committed this reel's file or logged it as posted, stop here.
    if (!DRY) {
      try { sh('git', ['pull', '--rebase', '--autostash', '--quiet']); } catch { console.log('stop: could not sync before posting (another run may own this reel)'); process.exit(0); }
      if (sh('git', ['ls-files', entry.file]).trim() || loadPosts().some((p) => p.date === now.date && (p.part ?? 1) === part && p.status === 'posted')) {
        console.log(`stop: reel ${now.date} #${part} was already claimed by another run`); process.exit(0);
      }
    }
    gitCommit(`reel ${now.date} #${part}`, [entry.file]);
    if (script.trial) entry.trial = script.trial; // trial reel: strangers only. MANUAL = Neel shares it with everyone himself, in the app
    entry.media_id = await publish(entry.file, {media_type: 'REELS', caption: withTags(script), thumb_offset: '500', ...(script.trial ? {trial_params: JSON.stringify({graduation_strategy: script.trial})} : {share_to_feed: 'true'})});
    entry.permalink = (await ig(`/${entry.media_id}`, {params: {fields: 'permalink'}})).permalink;
    entry.status = 'posted';
    if (script.next) write(script.style === 'island' ? 'data/island.json' : MORNING[script.style], script.next);
    // The same video as a story keeps the profile active daily. A failed story never fails the day.
    if (!script.noStory && !script.trial) try { entry.story_id = await publish(script.storyFile ?? entry.file, {media_type: 'STORIES'}); } // noStory: a repost whose story is already up
    catch (e) { entry.story_error = e.message.slice(0, 300); console.log(`story not posted: ${entry.story_error}`); }
  }
  console.log(`${entry.status}: ${script.style} "${script.hook}" ${entry.permalink ?? entry.file}`);
} catch (e) {
  entry.error = String(e.stderr || e.message).slice(-1500); // kept in data/posts.json so failures can be read without GitHub logs
  console.error(entry.error);
  process.exitCode = 1;
} finally {
  if (!DRY) {
    write('data/posts.json', posts);
    write('data/state.json', state);
    gitCommit(`log ${now.date} #${part}: ${entry.status}`, ['data']);
  }
}
