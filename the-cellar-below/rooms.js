// The rooms, as blocks in metres. x is right, y is up, and you walk towards smaller z. A room is cut out of solid rock.
import {Rock,EYE} from './world.js';
const at=(x,y,z)=>[x,y+EYE,z],zone=(x0,y0,z0,x1,y1,z1)=>({a:[Math.min(x0,x1),Math.min(y0,y1),Math.min(z0,z1)],b:[Math.max(x0,x1),Math.max(y0,y1),Math.max(z0,z1)]});
/** 1. The wine cellar: what a portal is, that things go through too, and that a fall carries you */
export function wine(){const r=new Rock([-10,-14,-42],[10,11,4]);
 // the first vault, with a gap across it
 r.cut(-4,0,1,4,4.2,-9.2).cut(-4,-9,-3.9,4,0,-7.1);r.moon(0,1,-4,-3.3,0,-.9,2.62).moon(2,1,-9.2,-3.5,0,-1.3,2.62);
 r.cut(-.8,0,-9.2,.8,2.5,-10.8);
 // the hall with the gallery and the gate
 r.cut(-6,0,-10.8,6,7,-22);r.fill(-6,0,-18.4,-3.1,3.5,-14);r.moon(0,1,-6,-17.6,3.5,-14.8,6.3).moon(0,-1,6,-17.6,0,-14.6,2.62);
 r.cut(-1.05,0,-22,1.05,2.8,-23.4);
 r.cut(6,4.5,-13.65,7.1,6.1,-12.15).cut(-6,4.9,-32.6,-5,6.4,-31.2);
 // the well: fall, and fly
 r.cut(-5,-13,-23.4,5,7.4,-37);r.fill(-5,-13,-23.4,5,0,-27);r.fill(-5,-13,-27,-1.5,-6,-30.6);r.fill(-5,-13,-32.6,5,0,-37);r.moon(1,1,-6,-4.9,-30.5,-1.6,-27.1).moon(2,-1,-23.4,-2.2,3.3,2.2,6.9).moon(1,-1,7.4,-2,-26.7,2,-24.2);
 r.cut(-.75,0,-37,.75,2.4,-38.6);
 // things you bump into but that are drawn as what they are
 r.fill(2.35,0,-3.5,3.95,1.6,-.3,'thing').fill(-1.5,0,.55,1.5,1.95,.95,'thing').fill(2.5,0,-13.4,5.9,2.7,-11.4,'thing').fill(-5.9,0,-13.2,-3.0,1.55,-11.6,'thing').fill(-4.95,0,-24.2,-4.2,.62,-23.5,'thing');
 return{name:'The Wine Cellar',lamp:17,warm:[[[-4,1.12,-2.1],[1,0,0],[0,1,0]],[[-2.4,1.12,-9.2],[0,0,1],[0,1,0]]],solids:r.solids,panels:r.panels,water:[{a:[-4,-7.1],b:[4,-3.9],y:-5.5},{a:[-5,-32.6],b:[5,-27],y:-9.6}],
  start:{p:at(0,0,-.4),yaw:0,n:0},marks:[{...zone(-2,0,-10.8,2,3,-12.4),p:at(0,0,-11.8),yaw:0,n:1,say:'An iron plate, a gate, and nobody to stand on the plate.'},{...zone(-2,0,-23.4,2,3,-25),p:at(0,0,-24.4),yaw:0,n:2,say:'Too wide to jump. It is a long way down, though.'}],
  things:[{k:'cask',p:[-4.6,3.5+.37,-16.2]}],plates:[{p:[0,0,-19.6],r:.72,gate:'g'}],gates:[{id:'g',a:[-1.05,0,-22.35],b:[1.05,2.8,-22.15]}],exit:zone(-.75,0,-37.9,.75,2.4,-38.6),
  /* for somebody who is stuck for a while, per part of the room */
  tips:[['There is pale stone on this side of the gap, and on the other side too.','One light here, one light over there. Then walk into this one.'],['Something heavy would do. There is a cask up on the gallery.','There is pale stone up on the gallery, and pale stone down here.'],['There is pale stone at the bottom of the well, and high above the gate behind you.','Fall into the one down there. You fly out of the one up here.']],
  /* moonlight through the window high in the hall, and one far above the well */
  moons:[{from:[12.9,9.6,-9.2],to:[-1.5,0,-17.5],w:.17,i:340},{from:[-11.6,11.3,-28.9],to:[.6,0,-34.9],w:.15,i:260}],
  creaks:[[3.1,.8,-1.9],[4.2,1.4,-12.4],[-4.4,.8,-12.4],[0,1.2,-37.9],[5.2,.6,-20.9]],
  /* where light comes from under the door: middle, floor, how far, how wide. What stands around and how it is built is in tools/cellar */
  gap:[0,0,-38.05,1.5],
  /* where the surroundings are caught for what shines, and what is said */env:[0,1.6,-4],play:'Go down',on:'Down the chute',wet:['The cellar gives you back.','You come up wet. The water stays black.','Somebody down there says you are welcome any time.'],end:'Behind it a chute goes down to the coal room. Something down there coughs.'}}
/** 2. The coal room: what falls in from high comes out just as fast. Up through a floor, across with a bucket, and then faster and faster */
export function coal(){const r=new Rock([-10,-10,-46],[20,16,6]),F=4.5;
 // where the chute drops you: a landing, a deep floor, and a ledge on the far side. Steep steps bring you back up
 r.cut(-5,0,2,5,8.6,-12);r.fill(-5,0,2,5,5.25,-1.2);r.fill(-5,0,-9,5,F,-12);r.moon(1,1,0,-2.2,-5.2,.8,-2.3).moon(1,1,0,-3.1,-8.75,-.1,-6.05);
 for(let i=0;i<21;i++)r.fill(3.6,0,-8.2+i/3,5,(i+1)*.25,-1.2,'step');
 r.cut(-2.35,8.6,-8.75,-.85,11,-7.15).cut(-4.5,7,2,-3.3,8.15,3.6);r.cut(-.9,F,-12,.9,F+2.5,-13.4);
 // the bunker: a shaft under your feet, and a plate in a hole in the wall
 r.cut(-6,-7.5,-13.4,6,9.6,-26);r.fill(-6,-7.5,-13.4,6,F,-16.4);r.fill(-1.3,-7.5,-16.4,1.3,-3.5,-19.6);r.moon(1,1,-3.5,-1.1,-19.4,1.1,-16.65).moon(0,1,-6,-22.15,3.2,-20.05,5.84);
 r.cut(6,-1.5,-22.3,8.3,3.3,-19.9);r.cut(6,F,-15.75,9.4,F+2.5,-14.05);
 // the long room: far too long for one fall
 r.cut(9.4,-5,-11,16.4,12,-41);r.fill(9.4,-5,-11,16.4,F,-18);r.fill(9.4,-5,-29,16.4,.5,-41);r.moon(1,1,F,11.4,-15.7,14.4,-12.9).moon(1,-1,12,11.4,-15.7,14.4,-12.9).moon(2,-1,-11,10.9,F,14.9,10.2);
 r.cut(12.1,12,-34.6,13.7,14,-33);r.cut(12.15,.5,-41,13.65,2.9,-42.6);
 // coal, and things you bump into
 r.heap(-5,-2.6,2.5,4.6,2.7,0,[-5,-8.6,-2.35,-1.2]).heap(-5,1.4,2.4,2.2,1.5,5.25,[-5,-1.1,-2.9,2]).heap(-6,-14.6,2.9,2.4,1.9,F,[-6,-16.3,-3.2,-13.4]).heap(16.4,-38.6,3.,4.2,2.3,.5,[13.95,-41,16.4,-34.4]).heap(16.4,-11,2.,3.2,1.7,F,[14.75,-14.4,16.4,-11]);
 r.fill(10.05,.5,-33.6,11.35,1.75,-31.6,'thing').fill(9.95,.5,-39.6,10.85,1.35,-38.7,'thing');
 return{name:'The Coal Room',lamp:17,warm:[[[-.7,0,-3.7],[0,1,0],[0,0,-1]],[[-1.6,0,-7.4],[0,1,0],[0,0,-1]]],solids:r.solids,panels:r.panels,heaps:r.heaps,water:[{a:[-6,-26],b:[6,-16.4],y:-4.6},{a:[9.4,-29],b:[16.4,-18],y:-2}],
  start:{p:at(0,5.25,.4),yaw:0,n:0,say:'Coal, as far as your lantern reaches. And somebody who coughs.'},
  marks:[{...zone(-3,F,-13.4,3,F+3,-15),p:at(0,F,-14.5),yaw:0,n:1,say:'An iron plate in a hole in the wall. Too far for your arms.'},{...zone(9.4,F,-16.4,12,F+3,-13.4),p:at(10.4,F,-14.9),yaw:-Math.PI/2,n:2,say:'A long way across. Much too far for one fall.'}],
  things:[{k:'tub',p:[3.4,F+.37,-14.9]}],plates:[{p:[7.15,-1.5,-21.1],r:1.1,gate:'g'}],gates:[{id:'g',a:[7.6,F,-15.75],b:[7.8,F+2.5,-14.05]}],exit:zone(12.15,.5,-41.9,13.65,2.9,-42.6),
  tips:[['There is pale stone in the floor right below you, and again on the far side.','What falls in from high, comes up just as high. So step off the edge, into your own light.'],['You cannot reach the plate. But there is pale stone in the wall right across from it.','Something heavy could fly there, if it falls far enough first. There is pale stone at the bottom of the shaft.'],['There is pale stone in the floor, and pale stone in the ceiling right above it. Step in, and keep falling.','You fall faster and faster. Now look at the pale wall, and move the light in the ceiling to it.']],
  /* moonlight down two coal hatches: on the slab where you come up, and on the far side of the long room */
  moons:[{from:[-3.0,23,-9.6],to:[-1.6,0,-7.35],w:.15,i:430},{from:[13.6,27,-31.6],to:[12.7,.5,-35.6],w:.14,i:520}],
  creaks:[[4.4,3,-3],[-4.6,1,-3],[5.4,5,-13.8],[12.9,1.7,-41.9],[10.7,1,-32.6]],gap:[12.9,.5,-42.05,1.5],cough:[0,5.95,-25.3],
  /* what you can see from where: a = the first room, b = the bunker, c and d = the long room */see:[{...zone(-9,-20,9,6,20,-12.7),cells:'ab'},{...zone(-9,-20,-12.7,6,20,-30),cells:'abc'},{...zone(6,-20,9,20,20,-50),cells:'bcd'}],
  env:[0,7.2,-5],play:'Down the chute',wet:['You come up wet, and blacker than before.','The water gives you back. It kept one button.','Something down there coughs, and pushes you up again.'],
  text:'The chute behind the wine cellar ends on a heap of coal. Somebody has shovelled here every night for three hundred years, and nobody ever told him to stop. You hear him cough.',
  end:'Behind it, it smells of old flowers and cold stone. That is the crypt, and somebody has left a lid open. That room is still being dug, so for now the stairs up are open.'}}
/** in the order in which you find them */
export const ROOMS=[['wine',wine],['coal',coal]];
