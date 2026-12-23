// Runs tools/hook.py on a finished reel. The queue script carries its own answers in "hook_test" (see the tool's header);
// battles are the same every day, so theirs come from the props: the first hit is the event.
import {sh} from './lib.mjs';
export const judge = (s) => s.hook_test ?? (s.style === 'swarm' && s.props?.events?.length ? {event: 2, event_at: s.props.events[0][0] / 30, question: 2, context: 0, lone: 0, words_at: 0} : null);
export function hookTest(script, file) {
  const j = judge(script);
  if (!j) return {score: 0, pass: false, fixes: ['no "hook_test" answers in the queue file']};
  try { return JSON.parse(sh('python3', ['tools/hook.py', file, '--judge', JSON.stringify(j), '--json'])); }
  catch (e) { if (e.stdout) return JSON.parse(e.stdout); throw e; } // the tool exits 1 when a reel fails
}
