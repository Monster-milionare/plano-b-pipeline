"""python arte_casa.py foto|banner [escala]: arte do canal Ze Lata"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
import base,bpy,cinema; from cenarios import *
modo=sys.argv[1]; esc=float(sys.argv[2]) if len(sys.argv)>2 else 1; base.limpar(); sc=bpy.context.scene; sc.render.engine="CYCLES"; c=sc.cycles; c.samples=24; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"; c.max_bounces=4; c.transparent_max_bounces=12; sc.view_settings.view_transform="Khronos PBR Neutral"; sc.view_settings.exposure=.75; sc.render.image_settings.file_format="JPEG"; sc.render.image_settings.quality=95; sc.render.resolution_percentage=int(100*esc)
def por(n,x,y,g,ra,su,b,hu,rot=0,abre=1,e=None,lx=0,z=0,t=.4):
    k={} if e is None else {"esc":e}; a=ELENCO[n]((x,y,z),0,**k); a.raiz.rotation_euler.z=rot; a.gesto(t,g,0,.5); a.olhar(lx,0,abre,ra,su); a.falar(b,hu); return a
if modo=="foto":
    d=CENARIOS["sala"](); [f(1.6) for f in d["anda"]]; sc.render.resolution_x=sc.render.resolution_y=800; por("zelata",0,-.3,"explica",0,.35,.7,1); luz("AREA",(0,-3,2.2),30,(1,.95,.9),1.6,(0,-.3,1.35)); cam=Camera(50,vazio((0,-.6,1.35)),2.4); cam.o.data.sensor_fit="AUTO"; cam.mira((.1,-3.3,1.5),(.03,-.3,1.5))
else:
    NEVOA.update(cor=(.3,.2,.1),k=.002); w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; cinema.degrade((.9,.7,.5),(.16,.12,.1),.4); pa=mat("parb",(.72,.36,.1),.8,bump=.18,escala=26); caixa(pa,(0,3.1,2),(24,.2,7)); caixa(mat("rodape",(.93,.88,.78),.5),(0,2.97,.15),(24,.06,.3)); caixa(mat("tacoc",(.36,.17,.07),.28,bump=.25,escala=5,estica=(1,9,1),cor2=(.46,.24,.1)),(0,0,-.05),(24,9,.1)); caixa(mat("tapetec",(.62,.07,.1),.95,bump=.8,escala=40),(0,-.1,.012),(11,2.6,.024))
    sc.render.resolution_x,sc.render.resolution_y=2048,1152
    por("zelata",-2.55,-.3,"explica",0,.3,.7,1,rot=.15,lx=.3); por("caramelo",-3.95,-.2,"festa",0,.3,.8,1,rot=.2,lx=.4); por("mae",2.7,-.3,"bravo",1,0,.95,-1,rot=-.2,lx=-.7); por("estudante",4.0,-.1,"medo",0,1,.8,-1,rot=-.2,lx=-.5)
    from gags import _chinelo; e=_chinelo(); e.location=(1.75,-.9,1.62); e.scale=(1.5,)*3; e.rotation_euler=(.9,.5,.9)
    [luz("AREA",(x,-5,3.4),85,(1,.93,.86),2.6,(x*.8,0,.9)) for x in (-3.4,0,3.4)]; luz("AREA",(0,1.5,4.5),60,(1,.8,.5),3,(0,2.5,1)); cam=Camera(60,None); cam.o.data.sensor_fit="HORIZONTAL"; cam.o.data.sensor_width=36; cam.mira((0,-17,1.35),(0,0,.98))
sc.render.filepath=f"/tmp/casa_{modo}.jpg"; bpy.ops.render.render(write_still=True)
