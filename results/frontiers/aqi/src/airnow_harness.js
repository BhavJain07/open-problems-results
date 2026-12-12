// Evaluate the AirNow concentration->AQI calculator functions (conc-aqi.js, as served
// by airnow.gov) on inputs read from stdin: lines "FUNC<TAB>input-string".
// Output: "FUNC<TAB>input<TAB>result". The calculator file is loaded unmodified into a
// sandbox with a stub `document`; only its pure functions are called.
const fs = require('fs'), vm = require('vm');
const src = fs.readFileSync(process.argv[2], 'utf8');
const ctx = { document: {}, alert: () => {}, Math, parseFloat, Infinity, console };
vm.createContext(ctx);
vm.runInContext(src, ctx);
const lines = fs.readFileSync(0, 'utf8').split('\n');
const out = [];
for (const ln of lines) {
  if (!ln) continue;
  const [f, x] = ln.split('\t');
  let r;
  try { r = ctx[f](x); } catch (e) { r = 'EXC:' + e.message; }
  let cat = '';
  if (typeof r === 'number') { try { cat = ctx.AQICategory(r); } catch (e) { cat = 'EXC'; } }
  out.push(f + '\t' + x + '\t' + r + '\t' + cat);
}
process.stdout.write(out.join('\n') + '\n');
