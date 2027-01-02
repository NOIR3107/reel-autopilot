import {Composition, registerRoot} from 'remotion';
import {Ad, AD_FRAMES} from './ad/Ad.jsx';
import {Kinetic, KINETIC_FRAMES} from './reels/Kinetic.jsx';
import {Teardown, TEARDOWN_FRAMES} from './reels/Teardown.jsx';
import {MikeEpisode, sceneFrames} from './reels/MikeEpisode.jsx';
import EPISODES from './reels/mike-episodes.json';
import {MikeStory} from './reels/MikeStory.jsx';
import {StoryReel, storyFrames} from './reels/StoryReel.jsx';
import {Explainer, explainerFrames} from './reels/Explainer.jsx';
import {Survival, survivalFrames} from './reels/Survival.jsx';
import {Island, islandFrames} from './reels/Island.jsx';
import {Race, raceFrames} from './reels/Race.jsx';
import {Swarm, swarmFrames} from './reels/Swarm.jsx';
import {Birthday, birthdayFrames} from './reels/Birthday.jsx';
import {Birthday2, birthday2Frames} from './reels/Birthday2.jsx';
import {Letters, lettersFrames} from './reels/Letters.jsx';
import {Signs, signsFrames} from './reels/Signs.jsx';
import {Letters2, letters2Frames} from './reels/Letters2.jsx';
import {NewYear, newYearFrames} from './reels/NewYear.jsx';
import {Owl, owlFrames} from './reels/Owl.jsx';
import {Tug, tugFrames} from './reels/Tug.jsx';
import {Wizards, wizardFrames} from './reels/Wizards.jsx';
import {Letters3, letters3Frames} from './reels/Letters3.jsx';
import {Battery, batteryFrames} from './reels/Battery.jsx';
import {Giant, giantFrames} from './reels/Giant.jsx';
import {Giant2, giant2Frames} from './reels/Giant2.jsx';
import {Birthday3, birthday3Frames} from './reels/Birthday3.jsx';
import {Birthday4, birthday4Frames} from './reels/Birthday4.jsx';
import {Months, monthsFrames} from './reels/Months.jsx';
import {Names, namesFrames} from './reels/Names.jsx';
import {Merge, mergeFrames} from './reels/Merge.jsx';
import {Brick, brickFrames} from './reels/Brick.jsx';
import {HallmarkReel, hallmarkFrames} from './reels/HallmarkReel.jsx';
import {Mindset, mindsetFrames} from './reels/Mindset.jsx';
import {Blueprint, blueprintFrames} from './reels/Blueprint.jsx';
import {Unneel, unneelFrames} from './reels/Unneel.jsx';
import {Arena, arenaSeconds} from './reels/Arena.jsx';
import {Ring, ringSeconds} from './reels/Ring.jsx';
import {Lyric, lyricSeconds} from './reels/Lyric.jsx';
import {GunHook, HOOK_SECONDS} from './reels/GunHook.jsx';
import {GunGrowth, gunGrowthSeconds} from './reels/GunGrowth.jsx';
import {GunLove, gunLoveSeconds} from './reels/GunLove.jsx';
import {Factorial, factorialSeconds} from './reels/Factorial.jsx';
import {HfhEp1, ep1Seconds} from './reels/hfh/Ep1.jsx';
import {HfhEp2, ep2Seconds} from './reels/hfh/Ep2.jsx';
import {Pipton, piptonSeconds} from './reels/Pipton.jsx';
import {HfhEp3, ep3Seconds} from './reels/hfh/Ep3.jsx';
import {HfhEp4, ep4Seconds} from './reels/hfh/Ep4.jsx';
import {ColorBattle, battleSeconds} from './reels/ColorBattle.jsx';
import {HfhEp5, ep5Seconds} from './reels/hfh/Ep5.jsx';
import {HfhEp6, ep6Seconds} from './reels/hfh/Ep6.jsx';
import {HairTest} from './reels/hfh/HairTest.jsx';
import {Blocky, BLOCKY_SECONDS, BlockyWalk, WALK_SECONDS, BlockySoldier, SOLDIER_SECONDS, BlockyTaskForce, TF_SECONDS, BlockyFly, FLY_SECONDS} from './reels/Blocky.jsx';
import growth from '../data/lyric-growth.json';
import {Bridge, bridgeSeconds} from './reels/Bridge.jsx';

// One composition per style. The daily robot renders the one named in today's script, with the script's props.
const FPS = 30;
const size = {fps: FPS, width: 1080, height: 1920};

registerRoot(() => (
  <>
    <Composition id="ad" component={Ad} {...size} durationInFrames={AD_FRAMES} defaultProps={{trade: 'roofing', music: false}} />
    <Composition id="teardown" component={Teardown} {...size} durationInFrames={TEARDOWN_FRAMES} defaultProps={{music: false}} />
    <Composition id="kinetic" component={Kinetic} {...size} durationInFrames={KINETIC_FRAMES} defaultProps={{music: false}} />
    <Composition id="mike" component={MikeEpisode} {...size} durationInFrames={1} defaultProps={{scenes: EPISODES.story.scenes, music: false}}
      calculateMetadata={({props}) => ({durationInFrames: sceneFrames(props.scenes)})} />
    <Composition id="mikestory" component={MikeStory} {...size} durationInFrames={1} defaultProps={{scenes: EPISODES.story.scenes, music: false}}
      calculateMetadata={({props}) => ({durationInFrames: sceneFrames(props.scenes)})} />
    <Composition id="story" component={StoryReel} {...size} durationInFrames={1} defaultProps={{scenes: EPISODES.story.scenes, music: false}}
      calculateMetadata={({props}) => ({durationInFrames: storyFrames(props.scenes)})} />
    <Composition id="explainer" component={Explainer} {...size} durationInFrames={1} defaultProps={{scenes: [{sec: 2, vo: 'hi'}], music: false}}
      calculateMetadata={({props}) => ({durationInFrames: explainerFrames(props.scenes)})} />
    <Composition id="survival" component={Survival} {...size} durationInFrames={1} defaultProps={{scenes: [{sec: 2, vo: 'hi'}], music: false}}
      calculateMetadata={({props}) => ({durationInFrames: survivalFrames(props.scenes)})} />
    <Composition id="island" component={Island} {...size} durationInFrames={1} defaultProps={{scenes: [{sec: 2, vo: 'hi'}], music: false}}
      calculateMetadata={({props}) => ({durationInFrames: islandFrames(props.scenes)})} />
    <Composition id="hallmark" component={HallmarkReel} {...size} durationInFrames={hallmarkFrames()} defaultProps={{audio: 'hallmark.wav'}} />
    <Composition id="brick" component={Brick} {...size} durationInFrames={1} defaultProps={{seed: 3, audio: 'brick-sound.wav'}}
      calculateMetadata={({props}) => ({durationInFrames: brickFrames(props)})} />
    <Composition id="merge" component={Merge} {...size} durationInFrames={1} defaultProps={{seed: 1, every: 3, audio: 'merge-sound.wav'}}
      calculateMetadata={({props}) => ({durationInFrames: mergeFrames(props)})} />
    <Composition id="swarm" component={Swarm} {...size} durationInFrames={1} defaultProps={{n: 1, seed: 1, end: 900, winner: 0, trio: [], verbs: []}}
      calculateMetadata={({props}) => ({durationInFrames: swarmFrames(props)})} />
    <Composition id="birthday" component={Birthday} {...size} durationInFrames={1} defaultProps={{T: [], dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: birthdayFrames(props)})} />
    <Composition id="months" component={Months} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], said: [], votes: []}}
      calculateMetadata={({props}) => ({durationInFrames: monthsFrames(props)})} />
    <Composition id="names" component={Names} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], said: [], votes: []}}
      calculateMetadata={({props}) => ({durationInFrames: namesFrames(props)})} />
    <Composition id="birthday4" component={Birthday4} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 26, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: birthday4Frames(props)})} />
    <Composition id="birthday3" component={Birthday3} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], votes: {}}}
      calculateMetadata={({props}) => ({durationInFrames: birthday3Frames(props)})} />
    <Composition id="giant2" component={Giant2} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], n: 138, hp: 1000}}
      calculateMetadata={({props}) => ({durationInFrames: giant2Frames(props)})} />
    <Composition id="giant" component={Giant} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], n: 138, hp: 1000}}
      calculateMetadata={({props}) => ({durationInFrames: giantFrames(props)})} />
    <Composition id="signs" component={Signs} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: signsFrames(props)})} />
    <Composition id="newyear" component={NewYear} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: newYearFrames(props)})} />
    <Composition id="owl" component={Owl} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: owlFrames(props)})} />
    <Composition id="tug" component={Tug} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: tugFrames(props)})} />
    <Composition id="wizards" component={Wizards} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: wizardFrames(props)})} />
    <Composition id="letters3" component={Letters3} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: letters3Frames(props)})} />
    <Composition id="battery" component={Battery} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: batteryFrames(props)})} />
    <Composition id="letters2" component={Letters2} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: []}}
      calculateMetadata={({props}) => ({durationInFrames: letters2Frames(props)})} />
    <Composition id="letters" component={Letters} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], prey: 'MKQ'}}
      calculateMetadata={({props}) => ({durationInFrames: lettersFrames(props)})} />
    <Composition id="birthday2" component={Birthday2} {...size} durationInFrames={1} defaultProps={{T: [], W: {}, dur: 30, caps: [], votes: {}}}
      calculateMetadata={({props}) => ({durationInFrames: birthday2Frames(props)})} />
    <Composition id="race" component={Race} {...size} durationInFrames={1} defaultProps={{end: 60, music: false}}
      calculateMetadata={({props}) => ({durationInFrames: raceFrames(props)})} />
    <Composition id="unneel" component={Unneel} {...size} durationInFrames={1} defaultProps={{cards: [], sec: 2}}
      calculateMetadata={({props}) => ({durationInFrames: unneelFrames(props)})} />
    <Composition id="arena" component={Arena} {...size} durationInFrames={Math.round(arenaSeconds() * 30)} defaultProps={{music: true}} />
    <Composition id="blockyfly" component={BlockyFly} {...size} durationInFrames={FLY_SECONDS * 30} />
    <Composition id="blockytf" component={BlockyTaskForce} {...size} durationInFrames={TF_SECONDS * 30} />
    <Composition id="blockysoldier" component={BlockySoldier} {...size} durationInFrames={SOLDIER_SECONDS * 30} />
    <Composition id="blockywalk" component={BlockyWalk} {...size} durationInFrames={WALK_SECONDS * 30} />
    <Composition id="blocky" component={Blocky} {...size} durationInFrames={BLOCKY_SECONDS * 30} defaultProps={{audio: null}} />
    <Composition id="hairtest" component={HairTest} {...size} durationInFrames={30} />
    <Composition id="hfh-ep1" component={HfhEp1} {...size} durationInFrames={Math.round(ep1Seconds() * 30)} defaultProps={{audio: 'hfh-ep1.wav'}} />
    <Composition id="hfh-ep2" component={HfhEp2} {...size} durationInFrames={Math.round(ep2Seconds() * 30)} defaultProps={{audio: 'hfh-ep2.wav'}} />
    <Composition id="hfh-ep3" component={HfhEp3} {...size} durationInFrames={Math.round(ep3Seconds() * 30)} defaultProps={{audio: 'hfh-ep3.wav'}} />
    <Composition id="hfh-ep4" component={HfhEp4} {...size} durationInFrames={Math.round(ep4Seconds() * 30)} defaultProps={{audio: 'hfh-ep4.wav'}} />
    <Composition id="hfh-ep5" component={HfhEp5} {...size} durationInFrames={Math.round(ep5Seconds() * 30)} defaultProps={{audio: 'hfh-ep5.wav'}} />
    <Composition id="hfh-ep6" component={HfhEp6} {...size} durationInFrames={Math.round(ep6Seconds() * 30)} defaultProps={{audio: 'hfh-ep6.wav'}} />
    <Composition id="battle" component={ColorBattle} {...size} durationInFrames={Math.round(battleSeconds() * 30)} defaultProps={{audio: 'battle.wav'}} />
    <Composition id="pipton-ep1" component={Pipton} {...size} durationInFrames={Math.round(piptonSeconds() * 30)} defaultProps={{audio: 'pipton-ep1.wav'}} />
    <Composition id="factorial" component={Factorial} {...size} durationInFrames={Math.round(factorialSeconds() * 30)} defaultProps={{audio: null}} />
    <Composition id="gunlove" component={GunLove} {...size} durationInFrames={Math.round(gunLoveSeconds() * 30)} defaultProps={{audio: null}} />
    <Composition id="gungrowth" component={GunGrowth} {...size} durationInFrames={Math.round(gunGrowthSeconds() * 30)} defaultProps={{audio: null}} />
    <Composition id="gunhook" component={GunHook} {...size} durationInFrames={Math.round(HOOK_SECONDS * 30)} />
    <Composition id="lyric" component={Lyric} {...size} durationInFrames={Math.round(lyricSeconds(growth) * 30)} defaultProps={{script: growth, audio: null}} />
    <Composition id="ring" component={Ring} {...size} durationInFrames={Math.round(ringSeconds() * 30)} defaultProps={{music: true}} />
    <Composition id="bridge" component={Bridge} {...size} durationInFrames={Math.round(bridgeSeconds() * 30)} defaultProps={{music: true}} />
    <Composition id="mindset" component={Mindset} {...size} durationInFrames={1} defaultProps={{scenes: [{sec: 2, vo: 'hi'}], music: false}}
      calculateMetadata={({props}) => ({durationInFrames: mindsetFrames(props.scenes)})} />
    <Composition id="blueprint" component={Blueprint} {...size} durationInFrames={1} defaultProps={{scenes: [{sec: 2, vo: 'hi'}], music: false}}
      calculateMetadata={({props}) => ({durationInFrames: blueprintFrames(props.scenes)})} />
  </>
));
