import { SHAPES, withShape } from "/home/user/sonore-sketch/app/draw_harmonics/model.js";
const out={};
for (const id of Object.keys(SHAPES)) { for (const [f0,n] of [[100,40],[100,64],[50,64]]) { const s=withShape({phases:"cosine",seed:1,f0,levels_db:Array(n).fill(0)},id); out[`${id}@${s.f0}x${s.levels_db.length}`]=[s.f0,s.levels_db]; } }
console.log(JSON.stringify(out));
