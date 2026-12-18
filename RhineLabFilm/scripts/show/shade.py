"""Two inspection looks over evaluated Blender meshes. No film frames."""
VERT = """#version 330
uniform mat4 V, P, M;
uniform vec3 planes;
in vec3 position;
in vec3 normal;
in vec2 textureUV;
out vec3 eye, faced;
out vec2 uv;
void main() {
    mat4 model=V*M;
    vec4 p=model*vec4(position,1.);
    eye=p.xyz;
    mat3 mt=mat3(model);
    faced=mt*(normal/max(vec3(dot(mt[0],mt[0]),dot(mt[1],mt[1]),dot(mt[2],mt[2])),vec3(1.e-20)));
    uv=textureUV;
    gl_Position=P*p;
    // Preserve the perspective divide on slanted sheets, with a
    // tighter near plane for the tiny intervals between printed layers.
    if(planes.z>.5)gl_Position.z=planes.x*gl_Position.w+planes.y;
    else gl_Position.z=(-p.z-planes.x)*planes.y;
}
"""
FRAG = """#version 330
in vec3 eye, faced;
in vec2 uv;
uniform sampler2D still;
uniform vec4 look;
uniform float inv_width;
uniform bool rear;
layout(location=0) out vec4 colour;
layout(location=1) out vec4 surface;
void main(){
    vec3 crossed=cross(dFdx(eye),dFdy(eye));
    vec3 n=normalize(crossed);
    if(length(faced)>1e-7 && abs(dot(n,normalize(faced)))>.71)n=normalize(faced);
    if(n.z<0.)n=-n;
    vec3 key=normalize(vec3(-.59,.78,.68));
    float l=dot(n,key);
    float rim=pow(1.-abs(n.z),2.6);
    float spot=pow(max(0.,dot(n,normalize(vec3(-.45,.77,1.65)))),17.);
    float b=look.x;
    if(look.y>1.5&&look.y<2.5){
        if(any(lessThan(uv,vec2(.0)))||any(greaterThan(uv,vec2(1.))))discard;
        vec4 C=texture(still,uv);
        if(C.a<.29)discard;
        b=mix(.86,clamp(dot(C.rgb,vec3(.2627,.678,.0593))*1.153-.136,.085,.985),C.a);
    }
    float lev=.55+.32*l+.085*n.y+.09*n.z+.048*spot;
    if(look.y>.5&&look.y<2.5)lev=.96;
    if(look.y>2.5)lev=.82+.10*l+.055*n.z;
    vec3 c;
    if(!rear){
        c=vec3(.925,.956,.976)*(lev*b)+vec3(.085,.09,.105);
        c+=vec3(.095,.061,.018)*(b*(.54*l+.41));
        if(look.y<.5)c+=(rim*.141+spot*.084)*vec3(1.,.963,.899);
    }else{
        c=vec3(.106,.149,.17)+vec3(.713,.805,.828)*(lev*b);
        if(look.y<.5)c+=vec3(.227,.273,.265)*rim+vec3(.13,.12,.1)*spot;
        if(look.y>3.5)c=mix(vec3(.94,.962,.89),vec3(.49,.655,.694),b);
        else if(look.y>2.5)c=mix(c,vec3(.74,.902,.635),.57);
    }
    colour=vec4(c,1.);
    surface=vec4(n.xy,-eye.z*inv_width,look.z);
}
"""
COVER = """#version 330
out vec2 uv;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    uv=p;
    gl_Position=vec4(p*2.-1.,0.,1.);
}
"""
RESOLVE = """#version 330
in vec2 uv;
out vec4 final;
uniform sampler2D beauty, geom;
uniform vec2 px;
uniform bool rear;
uniform vec3 grid;
const vec2 dirs[8] = vec2[8](vec2(1,0),vec2(.707,.707),vec2(0,1),
    vec2(-.707,.707),vec2(-1,0),vec2(-.707,-.707),vec2(0,-1),vec2(.707,-.707));
float rule(vec2 p,float w) {
    vec2 q=abs(fract(p+.5)-.5)/max(fwidth(p),vec2(1e-6));
    return 1.-smoothstep(w*.34,.71+w*.43,min(q.x,q.y));
}
vec3 ground(vec2 point){
    vec2 q=(point-.5)*vec2(1.777778,1.);
    float vig=clamp(dot(q,q),0.,1.);
    vec3 col;
    if(rear){
        col=mix(vec3(.142,.193,.214),vec3(.073,.101,.115),.34+vig*.64);
        vec2 p=vec2(q.x,(q.y+.26)/grid.z);
        p=mat2(grid.x,-grid.y,grid.y,grid.x)*p;
        float gridminor=rule(p*16.,.48),gridmajor=rule(p*4.,1.28);
        float fog=1.-smoothstep(-.27,.59,q.y);
        col+=vec3(.067,.108,.122)*(gridminor*.53+gridmajor*.71)*fog;
        col+=vec3(.023,.036,.038)*(1.-vig);
    }else{
        col=mix(vec3(.817,.85,.861),vec3(.602,.649,.679),clamp(vig*.33+.565-point.y*.37,0.,1.));
        col+=vec3(.026,.025,.018)*(1.-vig);
    }
    return col;
}
void main(){
    vec4 r=texture(beauty,uv);
    vec4 base=texture(geom,uv);
    vec3 bg=ground(uv);
    if(r.w<.001){final=vec4(bg,1.);return;}
    float ink=.0,ao=.0,accent=.0,occl=.0;
    float width=1./px.x;
    for(int k=0;k<8;k++){
        vec2 d=dirs[k]*px;
        vec4 n=texture(geom,uv+d*1.34);
        float dz=(n.z-base.z)*width;
        float hard=smoothstep(.193,.812,length(n.xy-base.xy));
        float id=step(.014,abs(n.a-base.a));
        ink+=max(hard*.55,id+.55*smoothstep(2.85,17.,abs(dz)));
        accent+=smoothstep(1.46,7.,dz);
        float far0=base.z-texture(geom,uv+d*6.).z;
        float far1=base.z-texture(geom,uv+d*20.).z;
        ao+=smoothstep(1.5,10.,width*far0)*(1.-smoothstep(.12,.7,far0));
        occl+=smoothstep(6.,20.,width*far1)*(1.-smoothstep(.21,1.,far1));
    }
    ink=clamp(ink*.28,0.,1.);
    vec3 c=r.rgb/max(.001,r.a);
    if(rear){
        c*=1.-(ao*.025+occl*.012);
        c=mix(c,vec3(.092,.16,.188),.66*ink);
        c+=vec3(.17,.229,.21)*min(1.,.255*accent);
    }else{
        c*=1.-(.04*ao+.017*occl);
        c=mix(c,vec3(.13,.159,.172),.46*ink);
        c+=vec3(.093,.095,.091)*min(1.,.22*accent);
    }
    final=vec4(mix(bg,c,r.a),1.);
}
"""
GRAPH_VERTEX="""#version 330
in vec2 position;
in vec4 colour;
out vec4 tint;
void main(){
    tint=colour;
    gl_Position=vec4(position.x*2.-1.,1.-position.y*2.,0.,1.);
}
"""
GRAPH_PIXEL="""#version 330
in vec4 tint;
out vec4 pixel;
void main(){pixel=tint;}
"""
