"""python say.py who [line …] : records what is said in the games, with the voices of speak.py.
who = child (The Doll's House). Every line comes with the spelling that gives it the right melody."""
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[HERE]
from speak import *;ROOT=HERE+'/../../'
# who: (the voice to start from, how much smaller the person is, which text shows how they talk, how fast), the room, how much of it, and where the lines go
WHO={'child':(('bf_emma',1.28,'slow',.74),'nursery',.17,'the-dolls-house/voice')}
LINES={'child':{'start1':'Will you help me tidy up? Everything has its own place.','start2':'The dolls only move when you are not looking.','start3':('Do not turn your back on them. Oh. You have to.','Do not turn your back on them... Oh! You have to.'),'near1':'She is right beside you.','near2':'Do not breathe.','moved1':('I did not do that. Did you?','I did not do that... Did you?'),'dark1':'Who put out the light?','win1':('It looks just like home.','It looks just like home!'),'win2':'Now they have a place to live. And so do you.','win3':'They like it. They want you to stay.','caught1':'Now you have to stay with us.','caught2':('Now sit still. Dolls do not move.','Now, sit still! Dolls do not move.'),'caught3':('You will like it here. Everybody does, after a while.','You will like it here. Everybody does... after a while.')}}
if __name__=='__main__':
    who=sys.argv[1];(m,k,t,sp),ir,mix,out=WHO[who];out=os.environ.get('OUT',ROOT+out);os.makedirs(out,exist_ok=True);ref=throat(m,k,t,sp)
    for n,l in LINES[who].items():
        if len(sys.argv)>2 and n not in sys.argv[2:]:continue
        text,how=(l,None) if isinstance(l,str) else l;y=finish(take(text,ref,12,seed=sum(map(ord,who+n))%97,spoken=how),ir,mix);save(f'{out}/{n}.mp3',y,'72k');print('   ',n,f'{len(y)/SR:.1f} s',os.path.getsize(f'{out}/{n}.mp3')//1024,'kB',flush=True)
