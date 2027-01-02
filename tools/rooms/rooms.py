# Photographs the room of every game from outside its door, for the lobby: lobby/img/rooms/<folder>.jpg
# The sizes come from games.json ("room"). The picture is saved as light and not as a finished picture (the square root of a quarter of it),
# so that it gets the same glow, grain and colours as the rest of the lobby.
#   serve the repository on port 8144, then:   python tools/rooms/rooms.py [folder ...]        RAW=1 OUT=dir: a normal picture, to look at
# Needs playwright and pillow.
import asyncio,sys,json,os,io
from PIL import Image
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# what differs per game: what to do first, one metre in the units of that game, height of the floor, where the door is (z), and how the scene is reached
GAME="({r:GAME.G.r,scene:GAME.G.scene})"
HOW={
 'dinner-with-count-vesper':dict(js="document.getElementById('go').click()",wait=5000),
 'the-counts-chess':dict(m=1/.085,floor=-.62-.75/.085,door=13.3+1.25/.085,size=1024),
 'can-we-fix-this':dict(m=1/.16,floor=-.80/.16,door=9+1.1/.16,size=1024,get="({r:IIDY_VIEW.renderer,scene:IIDY_VIEW.scene})",ready="window.IIDY_VIEW&&!document.getElementById('load')"),
 'the-organ':dict(door=2.85,wait=2500,js='0'),
 # without the wall with the door, and with everybody on their way to you
 'the-dolls-house':dict(door=2.65,wait=4500,js="(async()=>{const S=DOLLS.S;await S.invite(['clara','jester','soldier','bear','baby','twin']);for(const k in S.A.parts)if(/2@|(paper|cream|gold|wax|iron)@back/.test(k))S.A.parts[k].visible=false;S.LAMP.uC.value[2].set(.3,1.5,3.6,11);S.free={eye:[0,1.68,5.2],aim:[0,1.68,-4],w:3,h:3};const V=S.EYE.constructor,e=new V(0,1.5,5);for(const[k,x,z,s,g]of[['clara',-.62,-.35,3,1],['twin',.62,-.10,1,-1],['soldier',1.30,-.62,1,1],['bear',1.66,.72,2,1],['jester',-1.55,.55,1,-1],['baby',.05,.95,2,1]])S.have[k].set(x,z,Math.atan2(e.x-x,e.z-z),s,g,e);S.dirty=true})()"),
 'is-it-dead-yet':dict(floor=-.86,door=3.4,get="({r:spel.view.renderer,scene:spel.view.scene})",ready="window.spel&&spel.view&&spel.view.renderer"),
}
SHOOT="""async([get,e,a,f,S,raw])=>{const{r,scene}=eval(get),T=await import('three'),{Post}=await import('/ROOMS/post.js');r.domElement.className='me';r.setPixelRatio(1);r.setSize(S,S,false);
 const P=new Post(r);P.sharp=true;P.size(S,S,3);P.ap=0;if(!raw){P.bloom.render=()=>{};P.end=new T.ShaderMaterial({uniforms:{tC:{value:null},time:{value:0}},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 vUv;uniform sampler2D tC;void main(){gl_FragColor=vec4(sqrt(clamp(texture2D(tC,vUv).rgb*.25,0.,1.)),1.);}',depthTest:false,depthWrite:false})}
 const c=new T.PerspectiveCamera(f,1,.05,400);c.position.set(...e);c.lookAt(...a);c.updateMatrixWorld();scene.traverse(o=>{const u=o.material?.uniforms;if(o.isPoints&&u?.k)u.k.value=S/(2*Math.tan(f*Math.PI/360))*(o.userData.big||1)});
 r.toneMapping=T.NoToneMapping;r.setScissorTest(false);r.setViewport(0,0,S,S);r.shadowMap.needsUpdate=true;P.render(scene,c,5,1.3);P.render(scene,c,5,1.3)}"""
async def post(r):
  p=r.request.url.split('/ROOMS/')[1].split('?')[0]; f=os.path.join(ROOT,'lobby/js/post.js') if p=='post.js' else os.path.join(ROOT,'lobby/vendor/addons',p)
  await r.fulfill(status=200,content_type='text/javascript',body=open(f).read().replace("from 'three/addons/","from '/ROOMS/"))
async def main():
  base=os.environ.get('URL','http://localhost:8144/'+os.environ.get('TREE','CB')); raw=bool(os.environ.get('RAW')); out=os.environ.get('OUT',os.path.join(ROOT,'lobby/img/rooms')); os.makedirs(out,exist_ok=True)
  G=[g for g in json.load(open(os.path.join(ROOT,'games.json'))) if 'room' in g and (not sys.argv[1:] or g['folder'] in sys.argv[1:])]
  async with async_playwright() as pw:
    b=await pw.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    for g in G:
      h=HOW.get(g['folder'],{}); v=g['room']; m=h.get('m',1); size=h.get('size',768); S=int(size*(1 if raw else 1.5)); z=h.get('door',v['d'])+v['from']*m; y=h.get('floor',0)+1.68*m
      p=await (await b.new_context(viewport={'width':S,'height':S})).new_page(); E=[]; p.on('pageerror',lambda e:E.append(str(e)[:300])); await p.route('**/ROOMS/**',post)
      await p.add_init_script("const q=window.requestAnimationFrame.bind(window);window.STOP=false;window.requestAnimationFrame=f=>window.STOP?0:q(f)")
      await p.goto(f"{base}/{g['folder']}/"); await p.wait_for_function(h.get('ready','window.GAME&&document.getElementById("go")'),timeout=200000); await p.wait_for_timeout(600)
      if h.get('js'): await p.evaluate(h['js']); await p.wait_for_timeout(h.get('wait',1500))
      await p.evaluate("window.STOP=true"); await p.wait_for_timeout(200)
      await p.add_style_tag(content='body *{visibility:hidden!important}canvas.me{visibility:visible!important;position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;z-index:99999!important;transform:none!important}')
      await p.evaluate(SHOOT,[h.get('get',GAME),[0,y,z],[0,y,z-9],v['angle'],S,raw]); await p.wait_for_timeout(150)
      im=Image.open(io.BytesIO(await p.screenshot(timeout=300000))).convert('RGB').resize((size,size),Image.LANCZOS); f=os.path.join(out,g['folder']+('.png' if raw else '.jpg')); im.save(f,**({} if raw else {'quality':80,'subsampling':0,'optimize':True})); print(f,os.path.getsize(f)//1024,'kB',E[:2]); await p.context.close()
    await b.close()
asyncio.run(main())
