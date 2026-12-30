// THE STORY. All texts, items and answers in one place. The truth, in short:
// 1412: the ground would not carry the house. Count Vesper climbed into the foundation himself and promised that no one
// under his roof would ever be lost. Nobody thought about who would tell him when it was over. He is the house.
// 1866: Lady Mourne died. The house refused to lose her and grew the East Wing to go and look for her. 1867: it found her.
// Since then it finds everybody. The steward, Mr Rook, wanted to leave. He is still trying.
export const ROOMS = { // i, j, w, h on the 11 x 11 lattice
  hall:       { n: 'Vestibule',      i: 4, j: 9, w: 3, h: 2 },
  linen:      { n: 'Linen Room',     i: 8, j: 9, w: 2, h: 2, safe: true },
  infirmary:  { n: 'Infirmary',      i: 0, j: 9, w: 2, h: 2, safe: true },
  library:    { n: 'Library',        i: 0, j: 6, w: 3, h: 3 },
  kitchen:    { n: 'Kitchen',        i: 0, j: 1, w: 3, h: 2 },
  gallery:    { n: 'Family Gallery', i: 3, j: 4, w: 5, h: 1 },
  music:      { n: 'Music Room',     i: 8, j: 5, w: 3, h: 3 },
  cabin:      { n: "Captain's Room", i: 8, j: 0, w: 3, h: 2 },
  foundation: { n: 'The Foundation', i: 4, j: 0, w: 3, h: 3 }
};
export const ITEMS = {
  plan:    { n: 'Floor plan', d: 'Rooms only. Someone wrote across the corridors: "Do not bother. They move."' },
  pistol:  { n: 'Signal pistol', d: "Captain Grimsby's. It fires one burning flare at a time. The light should hold anything that prefers the dark." },
  cabinkey:{ n: 'Brass key', d: 'The label says "Capt. G. – knock first". Opens the Captain\'s Room.' },
  sheetA:  { n: 'Torn music, left half', d: 'The first half of a tune. The other half is missing.' },
  sheetB:  { n: 'Torn music, right half', d: 'The second half of a tune. The first half is missing.' },
  sheet:   { n: 'The Finding Song', d: 'Two halves, one tune: E – G – A – G – D. In pencil: "Play it, and he knows where I am."' },
  raven:   { n: 'Raven medallion', d: "The steward's seal. Fits the door of the Foundation." },
  rose:    { n: 'Rose medallion', d: "Lady Mourne's seal. Fits the door of the Foundation." },
  anchor:  { n: 'Anchor medallion', d: "Captain Grimsby's seal. Fits the door of the Foundation." },
  salts:   { n: 'Smelling salts', d: 'Clears the head. Use it when your hands start shaking.' },
  flare:   { n: 'Flare cartridge', d: 'Ammunition for the signal pistol.' }
};
export const DOCS = {
  rules: { t: 'To the new maid', by: 'Lady Mourne, housekeeping, 1869', x: `Welcome to the East Wing. Four rules.

One. Count the doors when you go in. If the number is different when you come out, do not mention it. He finds it embarrassing.

Two. The Linen Room and the Infirmary are always where you left them. I asked him for that. When you are frightened, go there and close the door.

Three. If the candles go out one after the other, somebody is walking. Do not wait to see who.

Four. Nobody has ever been lost in this house. Please remember that I did not say it was good news.` },
  linen: { t: 'Laundry list', by: 'Linen Room, week 11', x: `Sheets, 14. Pillowcases, 22.

Sacks, flour, 1 missing. Again. Mr Rook says he needs it. I asked what for. He said: "It looks at faces."

He has not taken it off since Sunday. He eats under it.

Pillowcase, 1, found in a corridor that was not there on Monday. Folded very neatly. I think the house did it. It is trying to be helpful.` },
  doctor: { t: 'Report on Lady Mourne', by: 'Dr A. Finch, 3 November 1866', x: `Fever, ninth day. The patient died at twenty minutes to four this morning. I am certain. I have done this for thirty years.

When I tried to leave, the front door opened on the pantry. So did the back door. At noon I found a corridor behind the wardrobe. There had been no corridor. It ran forty yards east, and it was still getting longer. The plaster was wet.

The walls make a sound at night. The servants say it is the wind. It is not. It is somebody going from room to room, calling one name.

Later, in a different pen:
14 February 1867. Lady Mourne came to breakfast. She asked for toast. I have stopped practising medicine.` },
  cook: { t: "The cook's diary", by: 'Kitchen, undated', x: `Elsie gave notice and left by the yard door. She came back in through the linen cupboard, in tears. Gave notice again. Came in through the dumb waiter. The third time she just hung up her coat and started on the potatoes.

It is not cruel, I will say that. When I burnt my hand it turned the tap on for me.

Every clock in the house stops for one breath at a quarter past three. Mr Rook says that was the hour they put the last stone in, in 1412. He sets the big library clock to it when he wants his hiding place open. He thinks nobody knows. I know. I dust.

The Captain's key is on its hook, the Captain is not.` },
  chronicle: { t: 'Chronicle of the house', by: 'Library, volume I', x: `In the hungry winter of 1412 four hundred people came up the hill, because the Count had said his door was open. There was no house yet. There was a hole, and three times the walls had slid into it.

The Count was last seen on the evening of 17 December, at the edge of the pit, taking off his boots.

By morning the walls stood. Four hundred people slept inside and not one of them froze.

The Count's signature appears in these books for four and a half centuries. The hand never changes. The ink is always slightly damp, and it does not seem to have been written on the page. It seems to have come up through it.` },
  letter: { t: 'Unsent letter', by: 'Lady Mourne, Music Room', x: `My dear,

They think I married a man nobody ever sees. I married the warm step on the staircase, and the lamp that is always lit on the landing. You were very good company. I died, and I am sorry about that. I do not think I did it on purpose.

But I know what this wing is. You built every yard of it looking for me, and you have not been able to stop since. You found me years ago, my love. I am in the music room. I have told you so, but I do not think I count. I am one of the ones you are holding on to.

It has to be somebody who came in from outside.

I tore the song in two, so that Rook could not use it. One half is with the doctor. The other is behind the only man in this family who never looks at anything properly.` },
  log: { t: "Captain's log", by: 'Capt. J. Grimsby', x: `Day 1. Came for the weekend. Day 2. Tried to leave by the window. Came in by the window. Day 9,000 or thereabouts. Good beds.

I have navigated ice and mutiny, and I tell you this place is not a trap. A trap wants something. This is a man at the head of a table counting heads, over and over, terrified that he will come out one short.

Rook wanted to dig him out with a pickaxe. I said: and what holds the roof up then? So Rook made a door with three locks. One seal for him, one for the Lady, one for me. Nobody goes down there in a temper.

My seal is in the safe. The number is the year she came back. We none of us forget that one.` },
  confession: { t: 'Found in the safe', by: 'S. Rook, steward', x: `Captain, keep this with your seal.

I only want to go home. I have a sister in Whitby. I had. I have walked out of this house eleven hundred times.

It sees by light. Every candle is an eye. So I put them out, and I cover my face, and when a light does fall on me I lie down and I am a dead man. It never counts the dead twice. I have become very good at it.

If anyone comes in from outside with a lamp, I will have to take it from them. I am sorry. I will be as quick as I can. If I could get to the front door in the dark, just once, with nobody watching, I think it would let me.` },
  mason: { t: "The mason's ledger", by: 'Foundation, December 1412', x: `Every mason knows it. Bad ground wants something living in the wall. You use a hare, or a cat. I had brought a hare.

The Count looked at the hare for some time. Then he told me to let it go.

Nobody pushed him. I want that written down. He climbed in by himself and he asked me if the mortar was cold. He said: "Tell them no one under my roof shall be lost. As long as I am in it, I will know where everybody is."

I laid the last stone at a quarter past three.

He called through it, afterwards. He asked who would come and tell him when it was over, when everybody was safe. I said somebody would.

I have thought about it every day. We were all so tired. Nobody ever went down to tell him.` }
};
export const PORTRAITS = [ // order of the family paintings in the lobby
  ['Count Vesper', '"Master of this house, 1412 – ". The paint is dry, except around the eyes.'],
  ['Uncle Fang', '"Do not feed". He looks pleased to see you. He looks pleased to see everybody.'],
  ['Lady Mourne', '"1831 – 1866". Underneath, scratched in by hand: "and again from 1867".'],
  ['Captain Grimsby', '"Lost at sea, 1859. Found in the pantry, 1861". He looks past you, at nothing.'],
  ['The Unwrapped', '"A gift. We do not know who from". The eyes follow you a little late.']
];
export const OATH = [ // the last puzzle: complete the page. The first option is right; the screen shuffles them.
  { q: 'In the winter of 1412 the ground was given', o: ['Count Vesper', 'the mason', 'Lady Mourne', 'a hare'] },
  { q: 'He went into the wall', o: ['of his own free will', 'because he was pushed', 'to escape a debt', 'by accident'] },
  { q: 'and he promised that', o: ['no one under his roof would be lost', 'his family would never die', 'nobody would ever find him', 'the house would be avenged'] },
  { q: 'He has never stopped, because', o: ['nobody ever told him that everyone is safe', 'Lady Mourne asked him not to', 'Mr Rook locked the door', 'he likes frightening people'] }
];
export const ENDINGS = {
  release: { t: 'Everyone is found', x: `You put your hand on the stone and say it out loud. "They made it. All four hundred. It is over. Everybody is safe."

For a while nothing happens. Then the whole house breathes out.

The corridors of the East Wing fold up, one by one, like a man putting away his maps. There are eleven yards of it left, with a window at the end. A door you have not seen before stands open on wet grass.

Mr Rook goes first. On the step he takes off the sack and folds it. He does not look back. He is looking for the road to Whitby.` },
  stay: { t: 'He never moved out', x: `You tell him that everyone is safe. The house goes quiet, and you feel it start to let go. So you add: "But you could stay. If you want to. They would miss you."

It takes him some time. Nobody has asked him what he wants since 1412.

The East Wing stops moving. The doors stay where they are, and they open from both sides. Mr Rook tries the front door, twice, to be sure. Then he comes back for his coat, and leaves.

In the Grand Hall a candle lights itself. After that, all of them. Somewhere above you a floorboard creaks. It sounds like a man leaning back in his chair.` }
};
