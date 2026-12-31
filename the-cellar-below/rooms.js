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
 r.cut(6,4.5,-13.65,7.1,6.1,-12.15).cut(-6.1,4.9,-32.6,-5,6.4,-31.2);
 // the well: fall, and fly
 r.cut(-5,-13,-23.4,5,7.4,-37);r.fill(-5,-13,-23.4,5,0,-27);r.fill(-5,-13,-27,-1.5,-6,-30.6);r.fill(-5,-13,-32.6,5,0,-37);r.moon(1,1,-6,-4.9,-30.5,-1.6,-27.1).moon(2,-1,-23.4,-2.2,3.3,2.2,6.9).moon(1,-1,7.4,-2,-26.7,2,-24.2);
 r.cut(-.75,0,-37,.75,2.4,-38.6);
 // things you bump into but that are drawn as what they are
 r.fill(2.35,0,-3.5,3.95,1.6,-.3,'thing').fill(-1.5,0,.55,1.5,1.95,.95,'thing').fill(2.5,0,-13.4,5.9,2.7,-11.4,'thing').fill(-5.9,0,-13.2,-3.0,1.55,-11.6,'thing').fill(-4.95,0,-24.2,-4.2,.62,-23.5,'thing');
 return{name:'The Wine Cellar',lamp:54,warm:[[[-4,1.12,-2.1],[1,0,0],[0,1,0]],[[-2.4,1.12,-9.2],[0,0,1],[0,1,0]]],solids:r.solids,panels:r.panels,deep:-7.4,water:[{a:[-4,-7.1],b:[4,-3.9],y:-5.5},{a:[-5,-32.6],b:[5,-27],y:-9.6}],
  start:{p:at(0,0,-.4),yaw:0,n:0},marks:[{...zone(-2,0,-10.8,2,3,-12.4),p:at(0,0,-11.8),yaw:0,n:1,say:'An iron plate, a gate, and nobody to stand on the plate.'},{...zone(-2,0,-23.4,2,3,-25),p:at(0,0,-24.4),yaw:0,n:2,say:'Too wide to jump. It is a long way down, though.'}],
  things:[{k:'cask',p:[-4.6,3.5+.37,-16.2]}],plates:[{p:[0,0,-19.6],r:.72,gate:'g'}],gates:[{id:'g',a:[-1.05,0,-22.35],b:[1.05,2.8,-22.15]}],exit:zone(-.75,0,-37.9,.75,2.4,-38.6),
  /* for somebody who is stuck for a while, per part of the room */
  tips:[['There is pale stone on this side of the gap, and on the other side too.','One light here, one light over there. Then walk into this one.'],['Something heavy would do. There is a cask up on the gallery.','There is pale stone up on the gallery, and pale stone down here.'],['There is pale stone at the bottom of the well, and high above the gate behind you.','Fall into the one down there. You fly out of the one up here.']],
  /* moonlight through the window high in the hall, and one far above the well */
  moons:[{from:[11.5,11.2,-12.9],to:[-1.5,0,-17.5],w:.17,i:420,shade:1},{from:[-11.5,11.4,-29.6],to:[.6,0,-34.9],w:.15,i:300}],
  creaks:[[3.1,.8,-1.9],[4.2,1.4,-12.4],[-4.4,.8,-12.4],[0,1.2,-37.9],[5.2,.6,-20.9]],
  dress:[['rib',0,0,-.05,0,[8,4.2,.55,.4]],['rib',0,0,-3.75,0,[8,4.2,.55,.4]],['rib',0,0,-7.3,0,[8,4.2,.55,.4]],['casks',3.15,0,-1.9,-1.5708,{n:2}],['rack',0,0,.75,Math.PI,{w:3}],['candle',3.15,1.37,-1.2],['candle',3.15,1.37,-2.6,.09],['web',-3.98,4.1,.9,1.5708,1.1],
   ['casks',4.2,0,-12.4,0,{n:2,two:1}],['casks',-4.45,0,-12.4,0,{n:2}],['candle',-4.6,1.37,-12.2],['rib',0,0,-10.95,0,[12,7,.6,.35]],['rib',0,0,-21.8,0,[12,7,.6,.35]],['candle',-5.6,3.5,-14.4],['candle',-3.5,3.5,-18.1,.1],['crate',5.3,0,-20.9,.3,.8],['crate',5.2,.8,-20.9,-.2,.55],['candle',5.25,1.35,-20.9],['window',6.02,4.5,-12.9,-1.5708,[1.5,1.6,[-1.2,0,-17.3]]],
   ['crate',-4.6,0,-23.9,.2,.6],['candle',-4.6,.6,-23.9],['rib',0,0,-26.6,0,[10,7.4,.5,.4]],['rib',0,0,-33.0,0,[10,7.4,.5,.4]],['candle',-1.2,0,-36.7],['candle',1.2,0,-36.7,.1],['candle',4.6,0,-24.0,.12],['web',4.98,7.3,-23.45,3.1416,1.4],['window',-5.02,4.9,-31.9,1.5708,[1.4,1.5,[.4,0,-34.8]]],['door',0,0,-38.05,0,[1.5,2.4]]]}}
