// Reads how each posted reel's first seconds really did, from Instagram: skip rate (share who left within 3 s) and average watch time.
// Read-only on Instagram. Writes data/hookstats.json, which tools/hook.py --calibrate compares with its own scores.
import {loadPosts, write, gitCommit, ig} from './lib.mjs';
const out = [];
for (const p of loadPosts().filter((p) => p.status === 'posted' && p.media_id)) {
  const row = {date: p.date, part: p.part ?? 1, style: p.style, hook: p.hook, seconds: p.seconds, file: p.file, permalink: p.permalink};
  for (const metric of ['reels_skip_rate', 'ig_reels_avg_watch_time', 'views', 'reach', 'shares', 'likes']) { // one by one: a metric Instagram won't give must not hide the rest
    try { const m = (await ig(`/${p.media_id}/insights`, {params: {metric}})).data[0]; row[metric] = m.values?.[0]?.value ?? m.total_value?.value ?? null; }
    catch (e) { row[metric] = null; row.error = e.message.slice(0, 120); }
  }
  out.push(row);
}
write('data/hookstats.json', out);
gitCommit('hook stats', ['data/hookstats.json']);
console.log(`${out.length} reels, ${out.filter((r) => r.reels_skip_rate != null).length} with a skip rate`);
