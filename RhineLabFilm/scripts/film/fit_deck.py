"""Fit a rigid, tilted rectangular sleeve to three surveyed corners.

The survey of the resting and turned racks is in image coordinates.
Coordinates are those of the top left, top right, bottom left corners
with 455 pixels taken off the top for the measurement crop. Some corners
carry extrapolated values because a nearer sleeve covers them.
This calibration is optional. The scene uses the saved physical transforms.
"""
import json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from timeline import ROOT

catalogue=[
 [(-86,94,40,77,-84,175),(8,118,138,107,5,210),(88,153,231,138,84,249),
  (169,183,321,175,160,298),(241,225,400,217,228,349),(307,268,481,261,291,406),
  (368,314,552,311,348,464),(424,366,614,366,395,528),(467,421,667,428,432,594),
  (507,480,711,493,470,660),(534,546,742,565,490,738),(554,616,766,645,510,818),
  (565,692,777,737,518,894),(574,777,786,831,519,985)],
 [(-81,108,-14,2,7,176),(10,150,76,48,104,217),(94,193,163,75,196,262),
  (176,235,246,103,278,305),(251,284,317,135,358,361),(319,335,390,169,422,412),
  (381,383,453,213,488,470),(436,442,508,255,542,531),(482,501,555,307,586,594),
  (518,564,596,361,617,671),(545,632,634,423,630,753),(558,706,653,492,638,840),
  (563,787,667,569,634,934),(564,886,675,643,626,1040)]]
control=[
 [(-151,160,31,143,-161,291),(-52,204,144,191,-66,346),(45,256,251,244,28,413),
  (132,311,349,302,108,482),(210,371,439,365,178,558),(274,436,520,436,234,628),
  (327,505,586,514,282,709),(368,582,644,597,315,791),(399,663,686,686,344,883),
  (413,745,712,785,350,980)],
 [(-117,232,-67,57,11,313),(-31,276,42,97,89,360),(58,328,142,139,183,410),
  (143,389,232,187,264,479),(219,456,315,239,342,556),(283,529,390,300,401,635),
  (340,612,458,362,451,721),(397,699,519,437,502,810),(453,781,578,531,547,905),
  (487,871,611,627,569,993)]]
def project(vec):
    x,y,scale,ax,ay,az,stretch=vec
    # Z is compressed on the rack parent, preserving clearance during roll.
    rot=Rotation.from_euler('xyz',(ax,ay,az),degrees=True).as_matrix()
    corners=np.array([[-109,78,0],[109,78,0],[-109,-78,0]])
    q=(corners*np.array([scale,scale*stretch,scale]))@rot.T
    projected=np.array([x-960,y-540])+q[:,:2]*[1,-1]
    return projected/(1-.282*q[:,2:3]/6500)+[960,540]

def solve(pairs):
    rows=[]
    for k,targets in enumerate(pairs):
        out=[]
        for ii,values in enumerate(targets):
            t=np.array(values).reshape(3,2)+[0,455]
            init=np.r_[(t[1]+t[2])*.5,np.linalg.norm(t[0]-t[1])/202,21.,23.,64 if k else 2,1.]
            scale=np.array([26,26,.12,21,18,18,.013])
            def residual(v):
                return np.r_[(project(v)-t).ravel(),(v-init)/scale]
            x=least_squares(residual,init,bounds=([-500,-200,.28,-27,-18,-25,.89],[1100,1600,2,69,66,95,1.18])).x
            out.append(x)
        rows.append(np.round(out,5).tolist())
    return rows

if __name__=='__main__':
    asset=ROOT/'assets/film/fan.json'
    asset.write_text(json.dumps({'intro':solve(control),'archive':solve(catalogue)},indent=1),'utf8')
