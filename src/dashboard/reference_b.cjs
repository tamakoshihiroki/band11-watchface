// キャンバスの描画ロジックとHTMLをそのまま使い、比較用の固定入力で展開する。
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '../..');
const file = rel => pathToFileURL(path.join(root, rel)).href;
const source = fs.readFileSync(path.join(root, 'design/canvas/FaceB.dc.html'), 'utf8');
const logic = source.match(/class Component[\s\S]*?(?=<\/script>)/)[0];
class DCLogic {}
const component = new (eval('(' + logic + ')'))();
component.props = {weather:'clear', time:'day', score:18, battery:78};
const values = component.renderVals();
const body = source.split('</helmet>')[1].split('</x-dc>')[0]
  .replace(/<sc-if value="{{(\w+)}}"[^>]*>([\s\S]*?)<\/sc-if>/g, (_,key,html)=>values[key]?html:'')
  .replace(/{{(\w+)}}/g, (_,key)=>values[key]);
const css = source.match(/<style>([\s\S]*?)<\/style>/)[1]
  .replace(/\.(sky|cel|wx|tint)-([\w]+)\{background-image:url\([^)]+\)/g, (_,group,name)=>{
    const asset = (group==='cel'?name:group+'_'+name)+'.png';
    return '.'+group+'-'+name+'{background-image:url("'+file('assets/bg_layers/canvas/'+asset)+'")';
  });
let fonts='';
for (const [family,rel] of [['Outfit','assets/type/outfit/Outfit.ttf'],['Noto Sans JP','assets/type/notojp/FaceB.ttf']]) {
  for (const weight of [300,400,500,700]) {
    fonts += `@font-face{font-family:"${family}";src:url("${file(rel)}");font-weight:${weight};font-variation-settings:"wght" ${weight}}`;
  }
}
fs.writeFileSync(process.argv[2], '<meta charset="utf-8"><style>'+css+fonts+
  '@page{size:212px 520px;margin:0}body{background:#141414}span{white-space:nowrap}</style>'+body);
