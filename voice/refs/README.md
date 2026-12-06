# Fixed character voices (Heroes for Hire)
Every episode copies these samples so the voices never change between lines or episodes.
Dispatch omnivoice.yml with inputs ref + ref_text:
- Noah (narrator, teen): ref=voice/refs/noah.wav, speed 1.1
  ref_text: In this world, sleep is illegal. If they catch you with your eyes closed for more than ten seconds, you disappear. My name is Arjun, and last night, I fell asleep in math class.
- Captain Halo (deep adult): ref=voice/refs/halo.wav, speed 0.95
  ref_text: I'm Captain Halo. People think I'm a hero, and honestly, most days, so do I. But every hero has a secret, and mine starts in a tunnel under Geneva.
- Doctor Ordinal (older British): ref=voice/refs/ordinal.wav, speed 0.9
  ref_text: I see every choice you make split in two. Left and right. Yes and no. Every branch is real, and I have counted all of them.
- Theo, adult (35, from ep 3): ref=voice/refs/theo.wav, speed 1.0
  ref_text: I waited twenty years for you to come back. Everyone said you were dead. I never stopped looking, not for one single day.
- Long episodes: split lines into batches of 8 (one job each) so no job hits the 90-minute limit.
- Commander Asha Grey (female, low): ref=voice/refs/asha.wav, speed 0.95
  ref_text: This is Commander Asha Grey, Task Force Zero. We move at night, we never miss, and we never, ever talk about what we've seen.
