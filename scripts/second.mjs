// Second Instagram account (token IG_TOKEN_2, passed in as IG_TOKEN). Posts the next clip in data/clips-b.json, two a day (Neel, Dec 25 2026): from 10 AM and from 6 PM US Eastern.
// Usage: node scripts/second.mjs check   (prints the account name, posts nothing)
//        node scripts/second.mjs stats   (prints how the last 12 posts did, posts nothing)
//        node scripts/second.mjs now     (does not wait for the time of day; still never more than two a day)
import {ig, read, write, sh, gitCommit, eastern} from './lib.mjs';
import {hookTest} from './hooktest.mjs';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
if (process.argv[2] === 'check') {
  const me = await ig('/me', {params: {fields: 'user_id,username,account_type'}});
  console.log(`second account: ${me.username} (${me.account_type})`);
  process.exit(0);
}
if (process.argv[2] === 'stats') {
  const {data} = await ig('/me/media', {params: {fields: 'id,permalink,timestamp,caption,like_count,comments_count', limit: '12'}});
  for (const m of data) {
    const row = {at: m.timestamp, url: m.permalink, first: (m.caption ?? '').slice(0, 45), likes: m.like_count, comments: m.comments_count};
    for (const metric of ['views', 'reach', 'reels_skip_rate', 'ig_reels_avg_watch_time', 'shares', 'saved']) { // one by one: a metric Instagram won't give must not hide the rest
      try { const v = (await ig(`/${m.id}/insights`, {params: {metric}})).data[0]; row[metric] = v.values?.[0]?.value ?? v.total_value?.value ?? null; } catch (e) { row[metric] = null; }
    }
    console.log('STAT ' + JSON.stringify(row));
  }
  process.exit(0);
}
const st = read('data/clips-b.json', {next: 0, clips: []}), {date: today, hour} = eastern(), done = st.lastDate === today ? st.count ?? 1 : 0;
const clip = st.clips[st.next ?? 0];
if (!clip) { console.log('no clips left for the second account'); process.exit(0); }
if (done >= (process.argv[2] === 'now' || hour >= 18 ? 2 : hour >= 10 ? 1 : 0)) { console.log(`posted ${done} today, next one not due yet`); process.exit(0); }
const hook = hookTest(clip, clip.file); // same rule as the main account: nothing under 90 goes out (Neel, Dec 23 2026)
if (!hook.pass) { console.log(`held ${clip.file}: hook ${hook.score}/100\n- ${hook.fixes.join('\n- ')}`); process.exit(0); }
const {user_id} = await ig('/me', {params: {fields: 'user_id'}});
const sha = sh('git', ['rev-parse', 'HEAD']).trim(), repo = process.env.GITHUB_REPOSITORY;
let id;
for (const url of [`https://cdn.jsdelivr.net/gh/${repo}@${sha}/${clip.file}`, `https://raw.githubusercontent.com/${repo}/${sha}/${clip.file}`]) {
  ({id} = await ig(`/${user_id}/media`, {method: 'POST', params: {media_type: 'REELS', video_url: url, caption: clip.caption, share_to_feed: 'true', ...(clip.collaborators && {collaborators: JSON.stringify(clip.collaborators)})}}));
  let s = 'IN_PROGRESS';
  for (let i = 0; i < 20 && s === 'IN_PROGRESS'; i++) { await sleep(30_000); s = (await ig(`/${id}`, {params: {fields: 'status_code'}})).status_code; }
  console.log(`${url} -> ${s}`);
  if (s === 'FINISHED') break;
  id = null;
}
if (!id) throw new Error('Instagram could not process the video');
const pub = await ig(`/${user_id}/media_publish`, {method: 'POST', params: {creation_id: id}});
write('data/clips-b.json', {...st, next: st.next + 1, lastDate: today, count: done + 1});
gitCommit(`second account: posted ${clip.file}`, ['data']);
console.log(`posted ${pub.id}`);
