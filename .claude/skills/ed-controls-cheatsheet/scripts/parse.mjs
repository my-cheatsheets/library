import fs from 'node:fs';

// Returns [{name, binds:[{slot, device, key, mods:[{device,key}]}], toggle}]
export function parseBinds(file) {
  const xml = fs.readFileSync(file, 'utf8').replace(/\r/g, '');
  const top = xml.replace(/^[\s\S]*?<Root[^>]*>/, '');
  const out = [];
  const re = /<(\w+)>([\s\S]*?)<\/\1>/g;
  let m;
  while ((m = re.exec(top))) {
    const [, name, body] = m;
    const binds = [];
    const bre = /<(Primary|Secondary|Binding) Device="([^"]*)" Key="([^"]*)"\s*(\/)?>/g;
    let b;
    while ((b = bre.exec(body))) {
      const [, slot, device, key, selfClose] = b;
      let mods = [];
      if (!selfClose) {
        const end = body.indexOf(`</${slot}>`, b.index);
        const inner = body.slice(b.index, end);
        mods = [...inner.matchAll(/<Modifier Device="([^"]*)" Key="([^"]*)"/g)].map((x) => ({ device: x[1], key: x[2] }));
      }
      if (device !== '{NoDevice}' && key) binds.push({ slot, device, key, mods });
    }
    const toggle = /<ToggleOn Value="1"/.test(body);
    const inverted = /<Inverted Value="1"/.test(body);
    if (binds.length) out.push({ name, binds, toggle, inverted });
  }
  return out;
}

if (process.argv[1]?.endsWith('parse.mjs') && process.argv[2]) {
  for (const c of parseBinds(process.argv[2])) {
    console.log(c.name, c.binds.map((b) => `${b.slot[0]}=${b.mods.map((x) => x.device + ':' + x.key + '+').join('')}${b.device}:${b.key}`).join(' | ') + (c.toggle ? ' [toggle]' : ''));
  }
}
