import { schwaLevels, INSTRUMENTS, TEXTBOOK, withShape, defaultSection, heardCount } from "/home/user/sonore-sketch/app/draw_harmonics/model.js";
console.log(schwaLevels(100,40).map(Math.round).join(" "));
console.log(JSON.stringify(defaultSection()));
console.log(TEXTBOOK.odd[1](10).join(" "));
console.log(TEXTBOOK.sawtooth[1](64).slice(-3).join(" "));
