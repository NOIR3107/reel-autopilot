// Counts which birthday (1 to 31) people commented on the newest posted birthday race. Read-only on Instagram; saves counts only, never names.
import {pathToFileURL} from 'node:url';
export const dateOf = (text) => { // "14", "14th May", "May 14 2005", "5/14" -> 14; null if there is no date
  const t = String(text).normalize('NFKC'), s = t.match(/(?<!\d)(\d{1,2})\s*[/.-]\s*(\d{1,2})(?!\d)/); let a = s ? [+s[1], +s[2]] : [...t.matchAll(/(?<!\d)\d{1,2}(?!\d)/g)].map((m) => +m[0]);
  if (s && a[0] <= 12 && a[1] > 12) a = [a[1]]; // month first
  return a.find((n) => n >= 1 && n <= 31) ?? null;
};
if (import.meta.url === pathToFileURL(process.argv[1] ?? '/').href) {
  const {loadPosts, read, write, gitCommit, ig} = await import('./lib.mjs');
  const {followers_count} = await ig('/me', {params: {fields: 'followers_count'}}); console.log(followers_count, 'followers'); // the army in the giant fight is exactly this big
  write('data/followers.json', [...read('data/followers.json', []), {at: new Date().toISOString(), count: followers_count}]); gitCommit('follower count', ['data/followers.json']);
  const p = loadPosts().filter((p) => p.status === 'posted' && p.media_id && /^Birthday race/.test(p.topic ?? '') ).at(-1); if (!p) throw new Error('no posted birthday race');
  const counts = Object.fromEntries([...Array(31)].map((_, i) => [i + 1, 0])); let total = 0, noDate = 0, after;
  do { const r = await ig(`/${p.media_id}/comments`, {params: {fields: 'text,username', limit: 50, ...(after && {after})}});
    for (const c of r.data) { if (c.username === 'neel.tripathi_') continue; total++; const n = dateOf(c.text); n ? counts[n]++ : noDate++; }
    after = r.paging?.next && r.paging.cursors?.after; } while (after);
  const m = await ig(`/${p.media_id}`, {params: {fields: 'comments_count,like_count'}}); let views = null; try { views = (await ig(`/${p.media_id}/insights`, {params: {metric: 'views'}})).data[0].values[0].value; } catch {}
  if (!total) { console.log(`0 of ${m.comments_count} comments readable, ${views} views: hand count kept`); process.exit(0); }
  write('data/birthday-counts.json', {file: p.file, permalink: p.permalink, at: new Date().toISOString(), comments_count: m.comments_count, likes: m.like_count, views, read: total, noDate, counts}); gitCommit('birthday comments counted', ['data/birthday-counts.json']);
  console.log(total, 'comments read,', noDate, 'without a date', JSON.stringify(counts));
}
