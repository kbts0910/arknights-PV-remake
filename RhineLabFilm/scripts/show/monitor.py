"""Render both technical views inside Blender's background Python.

The geometry is evaluated by Blender. The offscreen inspection passes use
OpenGL and do not inherit Cycles lights, shader transparency or film grain.
"""
import argparse,sys,os,time,json
from collections import deque,defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import *
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'cache/showlibs'))
import bpy as b, moderngl as gl, numpy as np
from PIL import Image
from gate import Gate
from solids import Library
from guides import Lines
import shade
def floats(x):
    return np.ascontiguousarray(x.T,dtype='f').tobytes()
class Monitor:
    def __init__(self,w,h,samples):
        self.w=w;self.h=h;size=(w,h)
        ctx=self.ctx=gl.create_standalone_context(require=330)
        print('GPU',ctx.info['GL_RENDERER'],size,samples,flush=True)
        self.body=ctx.program(vertex_shader=shade.VERT,fragment_shader=shade.FRAG)
        self.resolve=ctx.program(vertex_shader=shade.COVER,fragment_shader=shade.RESOLVE)
        self.draw=ctx.program(vertex_shader=shade.GRAPH_VERTEX,fragment_shader=shade.GRAPH_PIXEL)
        self.screen=ctx.vertex_array(self.resolve,[])
        self.guides=ctx.buffer(reserve=1024*1024,dynamic=True)
        self.guides_vao=ctx.vertex_array(self.draw,[(self.guides,'2f 4f','position','colour')])
        self.rendered=ctx.framebuffer([ctx.renderbuffer(size,4,samples,dtype=d) for d in ('f1','f4')],
                                      ctx.depth_renderbuffer(size,samples))
        self.diffuse=ctx.texture(size,4)
        self.gbuf=ctx.texture(size,4,dtype='f4')
        self.gbuf.filter=(gl.NEAREST,gl.NEAREST)
        for t in (self.diffuse,self.gbuf):t.repeat_x=t.repeat_y=False
        self.readable=ctx.framebuffer([self.diffuse,self.gbuf])
        self.final=ctx.framebuffer([ctx.renderbuffer(size,4,samples=samples)])
        self.frame=ctx.simple_framebuffer(size,components=4)
        self.resolve['beauty']=0;self.resolve['geom']=1;self.body['still']=2
        self.resolve['px']=(1./w,1./h)
        self.default=ctx.texture((1,1),4,b'\xff'*4)
        self.picture=None;self.tex=self.default
        self.geom=None;self.history=deque(maxlen=97)
        self.hist_for=None
    def set_shot(self,k):
        if self.geom:self.geom.close()
        if self.picture:self.picture.release();self.picture=None
        self.geom=Library(self.ctx,self.body,k)
        self.history.clear();self.hist_for=None
        if k in PORTRAITS:
            file=ROOT/'assets/film/portraits'/(PORTRAITS[k]+'.png')
            with Image.open(file) as src:
                im=src.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                tex=self.ctx.texture(im.size,4,im.tobytes())
                tex.repeat_x=tex.repeat_y=False;tex.build_mipmaps()
                self.picture=tex
        self.tex=self.picture or self.default
    def paint(self,gate,items,rear):
        ctx=self.ctx
        pr=self.body;comp=self.resolve
        self.rendered.use()
        self.rendered.clear(0.,0.,0.,0.,depth=1.)
        ctx.enable_only(gl.DEPTH_TEST);ctx.depth_func='<='
        w=gate.scale if rear else gate.width
        V=gate.observer if rear else gate.view
        P=gate.project if rear else gate.projection
        pr['V'].write(floats(V));pr['P'].write(floats(P))
        if rear:pr['planes']=(0.,1./(6*w),0.)
        elif gate.orthographic:pr['planes']=(gate.distance,1./gate.depth,0.)
        else:
            a=gate.distance*(.018 if gate.k=='bound' else .134)
            z=gate.distance+gate.depth*1.5
            pr['planes']=((z+a)/(z-a),-2.*z*a/(z-a),1.)
        pr['inv_width']=1./w;pr['rear']=rear
        self.tex.use(2)
        matrix,look=pr['M'],pr['look']
        for geo,mat,ink,skip in items:
            if rear and skip==1 or not rear and skip==2:continue
            matrix.write(mat);look.value=ink
            geo.vao.render()
        ctx.copy_framebuffer(self.readable,self.rendered)
        self.final.use();ctx.enable_only(0)
        self.diffuse.use(0);self.gbuf.use(1)
        comp['rear']=rear
        # Orient the datum grid to the independent viewport.
        side=gate.side
        xx=side[0,0];yy=np.hypot(side[0,1],side[0,2])
        comp['grid']=(float(xx),float(yy),float(max(.227,abs(side[1,2])*.94)) if gate.k!='visit' else .366)
        self.screen.render(gl.TRIANGLES,vertices=3)
        if rear:
            lines=Lines(gate);lines.gate(self.history);data=lines.data()
            self.guides.write(data)
            ctx.enable_only(gl.BLEND);ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.guides_vao.render(gl.TRIANGLES,vertices=len(data))
        ctx.copy_framebuffer(self.frame,self.final)
        a=self.frame.read(components=3,alignment=1)
        return Image.frombytes('RGB',(self.w,self.h),a,'raw','RGB',0,-1)
    def take(self,s,k,f,dest):
        t=time.monotonic()
        # Refresh the trailing path on a random seek. It is the path of
        # the real scene camera, never a spline drawn by hand.
        if self.hist_for!=f-1:
            self.history.clear()
            if k in ('visit','bound','infusion','corridor','reels'):
                lo=673 if k=='visit' and f>=673 else CUTS[k][0]
                for j in range(max(lo,f-96),f):
                    s.frame_set(j)
                    c=s.camera.evaluated_get(b.context.evaluated_depsgraph_get())
                    self.history.append(np.array(c.matrix_world.translation))
        if k=='visit' and f==673:self.history.clear()
        s.frame_set(f)
        dg=b.context.evaluated_depsgraph_get()
        gate=Gate(k,f,s.camera.evaluated_get(dg),s,dg)
        self.history.append(gate.eye);self.hist_for=f
        items,total=self.geom.gather(dg,f)
        info=gate.present();info.update(bodies=len(items),triangles=total)
        paired=Image.new('RGB',(self.w*2,self.h))
        for j in (0,1):paired.paste(self.paint(gate,items,bool(j)),(j*self.w,0))
        file=dest/f'{f:04d}.jpg'
        temp=file.with_suffix('.working.jpg')
        paired.save(temp,quality=96,subsampling=0,optimize=False)
        os.replace(temp,file)
        file.with_suffix('.json').write_text(json.dumps(info,ensure_ascii=False),'utf8')
        return len(items),total,time.monotonic()-t
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--frames',default='all')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--out',type=Path,default=WORK)
    p.add_argument('--width',type=int,default=PW)
    p.add_argument('--samples',type=int,default=4)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert b.context.scene.name==MASTER
    output=opt.out;output.mkdir(parents=True,exist_ok=True)
    todo=defaultdict(list)
    for f in frames_for(opt.frames):
        if opt.resume and (output/f'{f:04d}.jpg').exists() and (output/f'{f:04d}.json').exists():continue
        todo[pick(f)].append(f)
    if not todo:return
    mon=Monitor(opt.width,round(opt.width*9/16),opt.samples)
    start=time.monotonic()
    for k,frames in todo.items():
        s=b.data.scenes[CUTS[k][2]]
        b.context.window.scene=s
        if 'Edit' in s.view_layers:b.context.window.view_layer=s.view_layers['Edit']
        b.context.evaluated_depsgraph_get()
        mon.set_shot(k)
        print('CAMERA',k,s.camera.name,'WINDOW',len(frames),flush=True)
        for i,f in enumerate(frames):
            n,count,dt=mon.take(s,k,f,output)
            if i%24==0 or i==len(frames)-1:print('PAIR',k,f,n,count,round(dt,3),round(time.monotonic()-start,2),flush=True)
    mon.geom.close()
if __name__=='__main__':main()
