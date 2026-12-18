// Feed the existing RhineLabUI-style cover layout with real video frames.
// Use only the polished 6.0 web build. All selected source times land
// exactly on the frame grid of both 25 and 60 fps.
import {copyFileSync, mkdirSync} from "node:fs";
import {execFileSync} from "node:child_process";
import {fileURLToPath} from "node:url";
import path from "node:path";
const root = fileURLToPath(new URL("../../",import.meta.url));
const out = path.join(root,"cache","cover-stage");
const ui = process.env.RHINE_UI || "../RhineLabUI";
const old = path.join(ui,"video/update-film/public");
const ff = process.env.FFMPEG || execFileSync("python",["-c","import imageio_ffmpeg as f;print(f.get_ffmpeg_exe())"],{encoding:"utf8"}).trim();
mkdirSync(out,{recursive:true});
copyFileSync(path.join(old,"fonts/MiSans-Bold.woff2"),path.join(out,"MiSans-Bold.woff2"));
copyFileSync(path.join(root,"scripts/show/cover.html"),path.join(out,"index.html"));
const inputs = [
  ["source",path.join(root,"reference/source.mp4"),25,0],
  ["six",path.join(old,"footage/current-boot.mp4"),60,5],
  ["astra",path.join(root,"renders/Visit-Full.mp4"),25,0]
];
for (const frame of [820,825,995]) {
  for (const [id,file,rate,off] of inputs) {
    const seconds=frame/25-off;
    const n=Math.round(rate*seconds);
    if(Math.abs(n/rate-seconds)>1.e-6)throw Error("not a shared frame");
    execFileSync(ff,["-hide_banner","-loglevel","error","-y","-threads","6","-ss",seconds.toFixed(3),
      "-i",file,"-map","0:v:0","-frames:v","1","-vf","scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24",
      "-update","1",path.join(out,id+"-"+frame+".png")],{stdio:"inherit"});
    console.log(frame,id,n,seconds.toFixed(3));
  }
}
