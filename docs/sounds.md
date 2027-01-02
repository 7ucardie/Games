# Where the sounds come from

The newest sounds are real recordings. All of them are free to use without conditions (CC0): you do not have to mention anybody. We do it anyway, because they did the work.

| Collection | What it is | Licence |
|---|---|---|
| [CC0 Public Domain Sounds](https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds) | Packs by rubberduck, Kenney, Ben Burnes, MissLav and others: wood, metal, glass, cloth, footsteps, creatures | CC0 |
| [ESC-50](https://github.com/karolpiczak/ESC-50) | 2000 recordings from Freesound. Only the clips that its licence file marks as CC0 are used | CC0 per clip |
| [Versilian Community Sample Library](https://github.com/sgossner/VCSL) | Real instruments, note by note: harpsichords, a church organ, bells, drums, harps | CC0 |
| [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) | A small orchestra: violins, violas, cellos, double bass, wood and brass | CC0 |

The voices come from a speech model: [Pocket TTS](https://github.com/kyutai-labs/pocket-tts) by Kyutai (weights CC BY 4.0). It needs a few seconds of somebody who speaks. Nobody real was used for that: the example is a voice of [Kokoro](https://github.com/hexgrad/kokoro) (Apache 2.0), made smaller or larger like a tape that runs faster or slower.

## How to make them

- `tools/sound/lib.py` finds a recording by its name, and plays real instruments at any pitch.
- `tools/sound/air.py` cuts, colours and mixes, and works out how a nursery, a hall or a crypt answers a sound.
- `tools/sound/pack.py` puts all short sounds of a game in one file, with several versions of each.
- `tools/sound/speak.py` lets somebody speak. It says every line a few times and keeps the take that is understood word for word. `tools/sound/say.py` has all the lines.
- One file per game: `tools/sound/dolls.py` is The Doll's House, `tools/sound/crypt.py` is The Crypt. Run them after you have put the four collections in one folder (`LIB`).
- `tools/sound/band.py` makes the small orchestra for music that is played live: a few notes of a music box, a church organ, flutes, strings, a harpsichord and drums. `shared/tune.js` plays the notes in between.

In a game, `Snd.pack(url)` plays them. It never takes the same version twice in a row, changes speed and volume a little every time, and knows how far away a sound is and how much of the room you hear (`shared/sound.js`).

## What is used where

### The Doll's House

- Instruments from the Versilian Community Sample Library (kalimba, glockenspiel, bass drum, sleigh bells) and the VSCO 2 Community Edition (violins, cellos, double bass)
- The voice of the child: Pocket TTS
- 100-CC0-SFX: slam_02, slam_04
- 100-CC0-wood-metal-SFX: wood_close_01, wood_hit_02, wood_hit_03, wood_hit_04, wood_hit_07, wood_hit_08, wood_hit_09
- 100-cc0-sfx-2: sfx100v2_glass_04
- 75-cc0-breaking-falling-hit-sfx: bfh1_glass_breaking_01, bfh1_glass_breaking_03, bfh1_wood_hit_01, bfh1_wood_hit_02, bfh1_wood_hit_03
- 80-CC0-RPG-SFX: item_wood_01, item_wood_02, item_wood_03, spell_fire_01, spell_fire_03
- BB_Retail Therapy Sample Pack: Ceramic Bowl 1, Ceramic Bowl 3, Ceramic Bowl 4, Ceramic Bowl 5, Course Fabric 1, Course Fabric 2, Course Fabric 4, Course Fabric 5, Muted Rolling 1, Smooth Texture 7
- Micro Pack - Kitchen Knives: Unpleasant Scraping 2
- Micro Pack - Organic Wooshes: Gentle Swish, Swish 2, Swish 4
- angerdog: angerdog2
- bb - Toolbox Rummaging (Sept 2021): Click 1, Click 2, Flashlight Clicky 1
- beast_or_animal: Growl, Growl 1, Growl 2
- kenney_impactsounds: footstep_carpet_000, footstep_carpet_001, footstep_carpet_002, footstep_carpet_003, footstep_carpet_004, footstep_wood_000, footstep_wood_001, footstep_wood_002, footstep_wood_003, footstep_wood_004, impactGeneric_light_000, impactGeneric_light_001, impactGeneric_light_002, impactGeneric_light_003, impactGeneric_light_004, impactMetal_light_001, impactMetal_light_002, impactMetal_light_003, impactMetal_light_004, impactPlank_medium_000, impactPlank_medium_001, impactPlank_medium_002, impactPlank_medium_003, impactPlank_medium_004, impactWood_light_000, impactWood_light_001, impactWood_light_002, impactWood_light_003, impactWood_light_004, impactWood_medium_000, impactWood_medium_001, impactWood_medium_002, impactWood_medium_003, impactWood_medium_004
- kenney_rpgaudio: beltHandle1, beltHandle2, bookPlace1, bookPlace2, cloth1, cloth2, cloth3, cloth4, creak1, creak2, doorClose_2, doorClose_4, metalClick, metalLatch, metalPot1, metalPot2, metalPot3
- 01 baby with hiccups.wav by PickleJones (http://www.freesound.org/people/PickleJones/sounds/151079/)
- 0524laugh.wav by sagetyrtle (http://www.freesound.org/people/sagetyrtle/sounds/73123/)
- Breathing.mp3 by movethemoon (http://www.freesound.org/people/movethemoon/sounds/205526/)
- Cackling Laugh.mp3 by fattirewhitey (http://www.freesound.org/people/fattirewhitey/sounds/259514/)
- Creaking pier by morosopher (http://www.freesound.org/people/morosopher/sounds/191497/)
- Crying baby.wav by ciccarelli (http://www.freesound.org/people/ciccarelli/sounds/185575/)
- Crying newborn baby child 3.WAV by the_yura (http://www.freesound.org/people/the_yura/sounds/211527/)
- FemaleLaughing.wav by morningfrost (http://www.freesound.org/people/morningfrost/sounds/118487/)
- More baby noises... by k3pp (http://www.freesound.org/people/k3pp/sounds/187207/)
- TICKTOCK.wav by needforsuv (http://www.freesound.org/people/needforsuv/sounds/191327/)
- Young girl laughing uncontrollably.mp3 by caculo (http://www.freesound.org/people/caculo/sounds/164243/)
- breathing_female.wav by Kuroseishin (http://www.freesound.org/people/Kuroseishin/sounds/95567/)
- evil-laugh.wav by dlovere (http://www.freesound.org/people/dlovere/sounds/167571/)
- fire burning.mp3 by SoundCollectah (http://www.freesound.org/people/SoundCollectah/sounds/158476/)
- kast_extreem_kraken.mp3 by stijnjobse (http://www.freesound.org/people/stijnjobse/sounds/103401/)
- laughs2.wav by sagetyrtle (http://www.freesound.org/people/sagetyrtle/sounds/36164/)
- man_breathing_asleep.wav by harleto (http://www.freesound.org/people/harleto/sounds/207116/)
- mantelclock.wav by photog123 (http://www.freesound.org/people/photog123/sounds/198965/)
- winter wind 01a.aiff by klangfabrik (http://www.freesound.org/people/klangfabrik/sounds/117504/)

### The Crypt

- Instruments from the Versilian Community Sample Library (claves, ratchet, bass drums, gong, cymbal, wine glasses, harp, glockenspiel, pipe organ) and the VSCO 2 Community Edition (violins, cellos)
- The voice of the man with the ropes: Pocket TTS
- 100-CC0-SFX: slam_02, slam_06, slam_07
- 100-CC0-wood-metal-SFX: wood_cracking_01, wood_cracking_02, wood_cracking_03, wood_cracking_04, wood_hit_04, wood_hit_05, wood_hit_06, wood_hit_07, wood_hit_08, wood_hit_09, wood_slam_02, wood_slam_03, wood_slam_04
- 100-cc0-sfx-2: sfx100v2_air_01, sfx100v2_air_02, sfx100v2_air_03, sfx100v2_footstep_wet_03, sfx100v2_stones_01, sfx100v2_stones_02, sfx100v2_stones_03
- 40-cc0-water-splash-slime-sfx: slime_08
- 75-cc0-breaking-falling-hit-sfx: bfh1_rock_breaking_01, bfh1_rock_breaking_02, bfh1_rock_falling_01, bfh1_rock_falling_03, bfh1_rock_falling_05, bfh1_rock_falling_06, bfh1_rock_falling_09, bfh1_wood_hit_01, bfh1_wood_hit_02
- 80-CC0-RPG-SFX: chain_01, chain_02, chain_03, creature_roar_03, spell_fire_01, spell_fire_02, spell_fire_05, spell_fire_07, stones_01, stones_02, stones_04
- 80-CC0-creature-SFX: breath
- 80-CC0-creature-sfx-2: breath_02, misc_17, monster_19, roar_04, roar_05
- BB_Retail Therapy Sample Pack: Course Fabric 1, Course Fabric 2, Course Fabric 3, Course Fabric 4, Course Fabric 5, Smooth Texture 1, Smooth Texture 7, Smooth Texture 8
- Micro Pack - Organic Wooshes: Classic Swish 1, Classic Swish 2, Classic Swish 3, Gentle Swish, Swish 2, Swish 3, Swish 4, Swish 5
- angerdog: angerdog2
- beast_or_animal: Growl 1, Growl 2
- kenney_impactsounds: impactGlass_heavy_001, impactMining_000, impactMining_001, impactMining_002, impactMining_003, impactMining_004, impactPlank_medium_000, impactPlank_medium_001, impactPlank_medium_002, impactPlank_medium_003, impactPlank_medium_004, impactPlate_heavy_002, impactPlate_light_000, impactPlate_light_002, impactPlate_light_003
- kenney_rpgaudio: beltHandle1, beltHandle2, cloth1, cloth2, cloth3, cloth4, creak3, doorClose_1, doorClose_2, doorClose_3, doorClose_4, dropLeather, metalLatch
- 20120202 Bangkok Thunderstorm by kijjaz (http://www.freesound.org/people/kijjaz/sounds/144891/)
- Blaffende hond2.wav by zeshoog (http://www.freesound.org/people/zeshoog/sounds/59513/)
- Breaking Glass #3.wav by Agaxly (http://www.freesound.org/people/Agaxly/sounds/233605/)
- Breathing.mp3 by movethemoon (http://www.freesound.org/people/movethemoon/sounds/205526/)
- Church Clock Strikes 12.wav by JarredGibb (http://www.freesound.org/people/JarredGibb/sounds/219044/)
- Creaking pier by morosopher (http://www.freesound.org/people/morosopher/sounds/191497/)
- Crying newborn baby child 3.WAV by the_yura (http://www.freesound.org/people/the_yura/sounds/211527/)
- Dock,Wood,Creak,Water,Laping.wav by Filipe Chagas (http://www.freesound.org/people/Filipe%20Chagas/sounds/91912/)
- Fire Crackling 01.wav by kingsrow (http://www.freesound.org/people/kingsrow/sounds/181563/)
- MAD CAT !.wav by temawas (http://www.freesound.org/people/temawas/sounds/133047/)
- Snoring by Erik Pritzens (http://www.freesound.org/people/Erik%20Pritzens/sounds/151557/)
- Splashing Water.wav by rafael45 (http://www.freesound.org/people/rafael45/sounds/241846/)
- Water drop by Elfman-Rox (http://www.freesound.org/people/Elfman-Rox/sounds/156907/)
- Water droplets by l3ardoc (http://www.freesound.org/people/l3ardoc/sounds/212604/)
- angry_dogs.wav by polipa (http://www.freesound.org/people/polipa/sounds/117271/)
- babys crying.mp3 by winsx87 (http://www.freesound.org/people/winsx87/sounds/152007/)
- breathing_female.wav by Kuroseishin (http://www.freesound.org/people/Kuroseishin/sounds/95567/)
- fire burning.mp3 by SoundCollectah (http://www.freesound.org/people/SoundCollectah/sounds/158476/)
- kast_extreem_kraken.mp3 by stijnjobse (http://www.freesound.org/people/stijnjobse/sounds/103401/)
- sorana bells_sette_casa.wav by dADDoiT (http://www.freesound.org/people/dADDoiT/sounds/56926/)
- water_splash_10shots.wav by vibe_crc (http://www.freesound.org/people/vibe_crc/sounds/50623/)
- winter wind 01a.aiff by klangfabrik (http://www.freesound.org/people/klangfabrik/sounds/117504/)
