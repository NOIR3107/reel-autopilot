// Writes the morning "Who wins?" swarm battle from data/swarm.json: a different trio every day.
// Each trio is a loop: trio[i] beats trio[(i + 1) % 3], said with verbs[i]. Follower requests ({user, trio}) go first.
import {pickSwarm} from '../src/reels/swarmSim.mjs';

const T = (a, b, c, verbs) => ({trio: [a, b, c].map(([name, emoji, color]) => ({name, emoji, color})), verbs});
export const TRIOS = [
  T(['Rock', '🪨', '#a3a9b5'], ['Scissors', '✂️', '#ff5d5d'], ['Paper', '📄', '#f4f1e6'], ['crushes', 'cut', 'covers']),
  T(['Fire', '🔥', '#ff7a2f'], ['Ice', '🧊', '#7fd8ff'], ['Water', '💧', '#3f8cff'], ['melts', 'freezes', 'puts out']),
  T(['Cat', '🐱', '#ffb347'], ['Mouse', '🐭', '#c9c9d1'], ['Elephant', '🐘', '#8fa3b8'], ['catches', 'scares', 'stomps']),
  T(['Phone', '📱', '#5ab0ff'], ['Study', '📚', '#ffd25a'], ['Sleep', '😴', '#b48cff'], ['kills', 'kills', 'kills']),
  T(['Medicine', '💊', '#ff6fa8'], ['Virus', '🦠', '#7dff6a'], ['Human', '🧍', '#ffcf9e'], ['kills', 'infects', 'makes']),
  T(['Vampire', '🧛', '#d43a4a'], ['Human', '🧑', '#ffcf9e'], ['Garlic', '🧄', '#f2ead3'], ['bites', 'eats', 'repels']),
  T(['Pizza', '🍕', '#ffb02e'], ['Burger', '🍔', '#d9893b'], ['Taco', '🌮', '#ffd84a'], ['beats', 'beats', 'beats']),
  T(['Lion', '🦁', '#f2a93b'], ['Hunter', '🤠', '#c98b5a'], ['Snake', '🐍', '#6bd46b'], ['eats', 'shoots', 'bites']),
  T(['Sun', '☀️', '#ffd23f'], ['Snowman', '⛄', '#e9f4ff'], ['Cloud', '☁️', '#b9c6d6'], ['melts', 'blocks', 'hides']),
  T(['Dog', '🐶', '#d9a066'], ['Cat', '🐱', '#ffb347'], ['Bee', '🐝', '#ffd400'], ['chases', 'swats', 'stings']),
  T(['Teacher', '👩‍🏫', '#7bc8ff'], ['Student', '🧑‍🎓', '#ffd25a'], ['Homework', '📝', '#f4f1e6'], ['scolds', 'finishes', 'stresses']),
  T(['Chai', '☕', '#c98b5a'], ['Biscuit', '🍪', '#e0b070'], ['Samosa', '🥟', '#f2c14e'], ['soaks', 'beats', 'beats']),
  T(['Alien', '👽', '#7dff6a'], ['Cow', '🐄', '#f4f1e6'], ['Farmer', '👨‍🌾', '#ffb347'], ['abducts', 'kicks', 'zaps']),
  T(['Lightning', '⚡', '#ffe14a'], ['Tree', '🌳', '#4fbf5a'], ['Axe', '🪓', '#c0c4cc'], ['strikes', 'breaks', 'chops']),
];

export function swarm(state = {}) {
  const n = (state.battle ?? 0) + 1, requests = state.requests ?? [];
  const req = requests[0], pick = req?.trio ?? TRIOS[(n - 1) % TRIOS.length];
  const sim = pickSwarm((state.seed ?? 0) + 1, 22, 48, (n - 1) % 3); // rotate who wins
  const [a, b, c] = pick.trio, W = pick.trio[sim.winner];
  return {
    script: {
      style: 'swarm', topic: `who wins ${n}: ${a.name} ${b.name} ${c.name}`, hook: 'Who wins?',
      caption: `${a.emoji} ${b.emoji} ${c.emoji} Who wins? Pick one before it ends 👀\n\n`
        + `${pick.trio.map((t, i) => `${t.name} ${pick.verbs[i]} ${pick.trio[(i + 1) % 3].name}`).join(', ').toLowerCase()}.`
        + `${req?.user ? `\nRequested by @${req.user}.` : ''}\n\nComment the next battle and I'll make it 👇\n\n`
        + '#whowins #simulation #satisfying #rockpaperscissors #reels',
      props: {n, trio: pick.trio, verbs: pick.verbs, seed: sim.seed, end: sim.end, winner: sim.winner, events: sim.events},
    },
    next: {...state, battle: n, seed: sim.seed, wins: [...(state.wins ?? []), W.name], requests: requests.slice(req ? 1 : 0)},
  };
}
