"""The acknowledgement strip moves left through a stationary window.
Text remains editable even when only part of the last letter is visible.
"""
sign=group('Record check',bx+bw-18,by+[99,99,87,94][idx],81,board)
dot=tile('Loaded',0,0,8.34,8.34,drk,1,sign)
blink(dot,[2793,3446,3893,4448],[2789,3443,3889,4444][idx])
txt='PERSONAL INFORMATION LOADED'
m,t,out=shader('Registration • entry','0a100d')
uv0=node(t,'TexCoord',-1075,294);uv0.object=sign
end=sep(t,uv0.outputs['Object'],0,-821,261)
limit=mathnode(t,'LESS_THAN',end,-7.6,-483,245)
lighting(m,t,limit)
slide_ack=group('Acknowledgement',p=sign)
line=text(txt,-265,-4.54,253.6,9.45,m,2,slide_ack,'Normal')
first=[2801,3458,3901,4458][idx]
for j,x in enumerate([0,34,52,75,106,138,161,183,202,216,227,236,242,247,250,252,253,254,255,256,256.5,257.4,258.6,259.4,260.6,262.2,264.1,265.0]):
    shift(slide_ack,first+j,265-x,0)
appear(line,first)
# The serial number is printed in short flashes. A separate grey layer
# sits directly on the backing film, below the clear vinyl insert.
pid=group('Serial number',([751,222,724,229][idx]),364,66,board)
serial=code+'-001'
wt=[126,109,125,110][idx]
start_n=[2819,3433,3878,4433][idx]
pulses=[[(2821,2823),(2825,2829)],[(3435,3436),(3440,3443)],
        [(3880,3881),(3885,3888)],[(4435,4436),(4440,4443)]][idx]
span=windows([2982,3596,4145,4643],pulses[1][1]+1)
span=[(start_n,pulses[0][0]-1),(pulses[0][1]+1,pulses[1][0]-1)]+span
tile('Index',0,4.8,11,11,drk,1,pid)
text(serial,14,0,wt,12.14,drk,2,pid,'Label')
text(serial,22,17,wt,12.14,glass('867953',.266),0,pid,'Label')
tile('Index',9,21,11,11,glass('867953',.246),0,pid)
visibility(pid,*span)
