// The rules, free of any drawing. One card each (1 to 10), one bet, higher card wins. Each opponent has a tell when bluffing.
export const FOES=[{name:'Uncle Fang',k:1,chips:5,bluff:.5,call:6,tell:'look',sure:.9,voice:.7},{name:'Lady Mourne',k:2,chips:6,bluff:.38,call:6,tell:'blink',sure:.8,voice:1.5},{name:'Count Vesper',k:0,chips:8,bluff:.42,call:5,tell:'glow',sure:.7,voice:.55}];
export class Game{constructor(r=Math.random){this.r=r;this.i=0;this.you=6;this.hands=0;this.sit()}
 sit(){this.foe=FOES[this.i];this.them=this.foe.chips;this.table=0}
 /** the stakes go up by one coin after every six hands at a table */
 get stake(){return 1+(this.table/6|0)}
 get can(){return Math.min(this.stake,this.you,this.them)}
 /** deals and lets the opponent act first: returns whether they bet and whether their tell shows. Both sides always pay the same. */
 deal(){const a=1+(this.r()*10|0);let b;do b=1+(this.r()*10|0);while(b===a);this.mine=a;this.theirs=b;const ante=this.can;this.you-=ante;this.them-=ante;this.pot=2*ante;this.hands++;this.now=this.stake;this.table++;
  this.more=Math.min(this.now,this.you,this.them);const f=this.foe,strong=b>=7,bluff=!strong&&b<=4&&this.more>0&&this.r()<f.bluff,bet=bluff||strong&&this.more>0;if(bet){this.them-=this.more;this.pot+=this.more}this.bet=bet;
  return{ante,bet,bluff,tell:bet&&this.r()<(bluff?f.sure:(1-f.sure)*.4)}}
 moves(){return this.bet?['call','fold']:this.more>0?['bet','check']:['check']}
 act(m){let win,shown=false,folded=false;
  if(m==='fold')win=false;else{if(m==='call'){this.you-=this.more;this.pot+=this.more}
   if(m==='bet'){this.you-=this.more;this.pot+=this.more;if(this.theirs>=this.foe.call){this.them-=this.more;this.pot+=this.more}else folded=true}
   if(folded)win=true;else{shown=true;win=this.mine>this.theirs}}
  const pot=this.pot;if(win)this.you+=pot;else this.them+=pot;this.pot=0;return{win,shown,folded,card:this.theirs,pot,beaten:this.them<1,over:this.you<1}}
 /** the next opponent sits down; true when nobody is left */
 nextFoe(){this.i++;this.you+=2;if(this.i>=FOES.length)return true;this.sit();return false}
 get score(){return this.i*10+Math.max(0,this.you)}}
