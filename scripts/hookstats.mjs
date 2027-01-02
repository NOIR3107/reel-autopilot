// Reads how each posted reel's first seconds really did, from Instagram: skip rate (share who left within 3 s) and average watch time,
// and how many people the whole account reached each day, followers and strangers apart.
// Read-only on Instagram. Writes data/hookstats.json (tools/hook.py --calibrate compares it with its own scores) and data/account-reach.json.
import {loadPosts, read, write, gitCommit, ig} from './lib.mjs';
const old = new Map(read('data/hookstats.json', []).map((r) => [r.permalink, r])), since = new Date(Date.now() - 12 * 864e5).toISOString().slice(0, 10), out = [];
const num = (m) => m.values?.[0]?.value ?? m.total_value?.value ?? null, split = (m) => Object.fromEntries((m.total_value?.breakdowns?.[0]?.results ?? []).map((r) => [r.dimension_values[0], r.value]));
for (const p of loadPosts().filter((p) => p.status === 'posted' && p.media_id)) {
  if (p.date < since && old.has(p.permalink)) { out.push(old.get(p.permalink)); continue; } // older reels barely move, and asking for all of them outran the time limit
  const row = {date: p.date, part: p.part ?? 1, style: p.style, hook: p.hook, seconds: p.seconds, file: p.file, permalink: p.permalink, checked: new Date().toISOString()};
  for (const metric of ['reels_skip_rate', 'ig_reels_avg_watch_time', 'views', 'reach', 'shares', 'likes', 'comments', 'saved']) { // one by one: a metric Instagram won't give must not hide the rest
    try { row[metric] = num((await ig(`/${p.media_id}/insights`, {params: {metric}})).data[0]); }
    catch (e) { row[metric] = null; row.error = e.message.slice(0, 120); }
  }
  out.push(row);
}
write('data/hookstats.json', out);
const days = [];
for (let i = 29; i >= 0; i--) { const a = Math.floor(Date.now() / 864e5) * 86400 - i * 86400, row = {day: new Date(a * 1000).toISOString().slice(0, 10)};
  for (const metric of ['reach', 'views']) try { const m = (await ig('/me/insights', {params: {metric, period: 'day', metric_type: 'total_value', breakdown: metric === 'reach' ? 'follow_type' : 'follower_type', since: a, until: a + 86400}})).data[0]; row[metric] = num(m); Object.assign(row, Object.fromEntries(Object.entries(split(m)).map(([k, v]) => [`${metric}_${k}`, v]))); } catch (e) { row.error = e.message.slice(0, 200); }
  days.push(row); }
write('data/account-reach.json', days);
gitCommit('hook stats', ['data/hookstats.json', 'data/account-reach.json']);
console.log(`${out.length} reels, ${out.filter((r) => r.reels_skip_rate != null).length} with a skip rate; ${days.at(-2)?.error ?? 'daily reach read'}`);
