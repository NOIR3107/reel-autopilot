// Self-check: node scripts/test.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {slotFor, eastern, SLOTS} from './lib.mjs';
import {validate} from './validate.mjs';
import {score, groupMeans, bestSlot, ranks} from './weekly.mjs';
import {wantsCheck, keywordOf} from './replies.mjs';

// Time slots rotate, lock, and re-test the last 6 days of every 28.
const st = {start: '2026-11-01', locked_slot: null};
assert.deepEqual([0, 1, 2, 3].map((d) => slotFor(`2026-11-0${d + 1}`, st)), [10, 13, 17, 10]);
const locked = {start: '2026-11-01', locked_slot: 13, locked_on: '2026-11-15'};
assert.equal(slotFor('2026-11-20', locked), 13);
assert.ok(SLOTS.includes(slotFor('2026-12-10', locked)));
assert.deepEqual(eastern(new Date('2026-07-01T17:30:00Z')), {date: '2026-07-01', hour: 13, minute: 30}); // summer, UTC-4
assert.deepEqual(eastern(new Date('2026-12-01T03:30:00Z')), {date: '2026-11-30', hour: 22, minute: 30}); // winter, UTC-5

// Every style's sample script passes; common mistakes are caught.
const sample = (k) => JSON.parse(fs.readFileSync(new URL(`../test/samples/${k}.json`, import.meta.url)));
for (const k of ['story', 'kinetic', 'teardown', 'mike', 'ad']) assert.deepEqual(validate(sample(k)), [], k);
const kin = sample('kinetic');
assert.ok(validate({...kin, caption: kin.caption + ' 53% of homeowners leave'}, {quality: false}).some((e) => e.includes('53%')));
assert.ok(validate({...kin, caption: kin.caption.replace('Picture it.', 'Picture it — now.')}, {quality: false}).some((e) => e.includes('—')));
const twoInks = structuredClone(kin); twoInks.props.cards[1].bg = 'ink';
assert.ok(validate(twoInks, {quality: false}).some((e) => e.includes('same color')));
const longLine = structuredClone(kin); longLine.props.cards[2].text = 'Facebook sets all the rules';
assert.ok(validate(longLine, {quality: false}).some((e) => e.includes('over 12')));
const td = sample('teardown'); td.props.shop.phone = '(918) 555-0100';
assert.ok(validate(td, {quality: false}).some((e) => e.includes('phone')));
const mk = sample('mike'); mk.props.scenes[0].pose = 'dance';
assert.ok(validate(mk, {quality: false}).some((e) => e.includes('mood, pose')));
assert.ok(validate({...sample('ad'), props: {trade: 'pool'}}, {quality: false}).some((e) => e.includes('trade')));
assert.ok(validate({...kin, hook: 'So today I want to talk about websites.'}).some((e) => e.includes('needs 40+')));

// Scoring and summaries.
assert.deepEqual(ranks([1, 3, 2]), [0, 1, 0.5]);
const mkp = (i, style, slot) => ({style, slot, seconds: 30, stats: {reach: 100, likes: i, comments: 0, shares: i, saved: 0, ig_reels_avg_watch_time: i * 1000}});
const ps = [mkp(1, 'ad', 10), mkp(2, 'ad', 10), mkp(5, 'mike', 13), mkp(6, 'mike', 13), mkp(9, 'kinetic', 17), mkp(10, 'kinetic', 17)];
score(ps);
assert.ok(ps[5].score > ps[0].score);
assert.deepEqual(groupMeans(ps, 'style').map((g) => g.style), ['kinetic', 'mike', 'ad']);
assert.equal(bestSlot(ps.map((p, i) => ({...p, stats: {...p.stats, reach: i}}))), 17);

// Comment keyword match.
assert.ok(['WEBSITE', 'website pls', 'Website!', 'need a website'].every((x) => wantsCheck(x)));
assert.ok(!['websites are dead', 'nice', '', undefined].some((x) => wantsCheck(x)));
assert.equal(keywordOf('Follow-up automation: comment QUOTE and I will reply'), 'QUOTE');
assert.equal(keywordOf('Comment A or B.'), undefined);
assert.ok(wantsCheck('robot pls', 'ROBOT') && !wantsCheck('robots', 'ROBOT'));

// Hook gate: an unanswered reel, a dead opening and a claimed hit that isn't there all fail; a real hit passes.
const {hookTest, judge} = await import('./hooktest.mjs'); const {execFileSync} = await import('node:child_process');
const clip = (f, v, a) => (execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 'lavfi', '-i', v, '-f', 'lavfi', '-i', a, '-t', '6', '-pix_fmt', 'yuv420p', f]), f);
const good = {event: 2, event_at: 1, question: 2, context: 0, lone: 0, words_at: 0};
const dead = clip('/tmp/hook-dead.mp4', 'color=gray:s=270x480:r=30', 'anullsrc'), live = clip('/tmp/hook-live.mp4', "testsrc2=s=270x480:r=30,rotate='if(gt(t,1),2,0)'", "sine=300,volume='if(between(t,1,1.2),1,.2)':eval=frame");
assert.equal(hookTest({style: 'clip'}, live).pass, false);
assert.equal(hookTest({style: 'clip', hook_test: good}, dead).pass, false);
assert.equal(hookTest({style: 'clip', hook_test: good}, live).pass, true, JSON.stringify(hookTest({style: 'clip', hook_test: good}, live)));
assert.equal(hookTest({style: 'clip', hook_test: {...good, lone: 1}}, live).pass, false);
const {swarm} = await import('./swarm.mjs'); // every trio's battle opens with the clash inside the first second
for (let b = 0; b < 3; b++) assert.ok(judge(swarm({battle: b, seed: b * 9}).script).event_at < 1);

console.log('all checks passed');
