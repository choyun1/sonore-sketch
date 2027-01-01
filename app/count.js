// Visitor counting with GoatCounter (goatcounter.com), the same counter as sonore's site.
//
// GoatCounter keeps only totals: pages viewed, referring sites, browser, operating
// system, screen width, country and language. It sets no cookies and does not store
// IP addresses (https://www.goatcounter.com/help/privacy). The drawing travels in the
// part of a link after "#", which GoatCounter does not send, so drawings are never counted.
//
// Besides the page view, countEvent counts which tabs are opened and played, once each
// per visit, so the totals show which tabs people use.
//
// Nothing loads on any address but the published page, so the local preview and the
// tests send nothing.
const published = location.hostname === "choyun1.github.io";
const counted = new Set();
let waiting = []; // events from before GoatCounter's script has loaded

const send = (name) => window.goatcounter?.count?.({ path: `${location.pathname}${name}`, title: name, event: true });

if (published) {
  const script = document.createElement("script");
  script.async = true;
  script.src = "https://gc.zgo.at/count.js";
  script.dataset.goatcounter = "https://choyun1.goatcounter.com/count";
  script.addEventListener("load", () => { waiting.forEach(send); waiting = null; });
  document.head.append(script);
}

// Count one event, such as "play draw_voice", at most once per visit.
export function countEvent(name) {
  if (!published || counted.has(name)) return;
  counted.add(name);
  if (waiting) waiting.push(name);
  else send(name);
}
