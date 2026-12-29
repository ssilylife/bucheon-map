# 원본(이 폴더)을 한 파일로 묶어 ../index.html 로 만든다
import json,os
D=os.path.dirname(os.path.abspath(__file__))+'/';rd=lambda n:open(D+n,encoding='utf-8').read()
s=rd('index.html')
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def enc(l):  # 정수 → 글자 (5비트씩, 이어지면 +32)
    o=''
    for v in l:
        v=v*2 if v>=0 else -v*2-1
        while v>=32:o+=AB[v%32+32];v//=32
        o+=AB[v]
    return o
def pack(n):  # 좌표 차이값을 글자로 줄인다: [종류, 이름, [글자열...]]
    o=[]
    for f in json.loads(rd(n+'.json')):
        g=f['geometry'];t=g['type'];c=g['coordinates']
        if t=='LineString':r=[c]
        elif t in('Polygon','MultiLineString'):r=c
        elif t=='MultiPolygon':r=[x for p in c for x in p]
        else:continue
        L=[]
        for ring in r:
            px=py=0;l=[]
            for x,y in ring:
                x=round(x*1e5);y=round(y*1e5)
                l+=[x-px,y-py];px,py=x,y
            L.append(enc(l))
        o.append([f['properties'].get('k',0),f['properties'].get('n',''),L])
    return o
def packb():  # 건물: 이름이 없으니 외곽선만 이어 붙인다. 시작점은 앞 건물 기준, 닫는 점은 생략
    B=[[(round(x*1e5),round(y*1e5)) for x,y in f['geometry']['coordinates'][0]][:-1] for f in json.loads(rd('buildings.json'))]
    B.sort(key=lambda r:(r[0][1]//150,r[0][0]));o=[];sx=sy=0
    for r in B:
        l=[];px,py=sx,sy
        for x,y in r:l+=[x-px,y-py];px,py=x,y
        sx,sy=r[0];o.append(enc(l))
    return '.'.join(o)
js=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
tag=lambda n,v:f'<script type="application/json" id="d-{n}">{js(v)}</script>\n'
R('<link rel="stylesheet" href="leaflet.css">','<style>'+'\n'.join(l for l in rd('leaflet.css').split('\n'))+'</style>')
R('<script src="leaflet.js"></script>',tag('shops',json.loads(rd('shops.json')))+tag('places',json.loads(rd('places.json')))+'<script>'+rd('leaflet.js').replace('</script','<\\/script')+'</script>')
R("async function get(n){const r=await fetch(n+'.json');if(!r.ok)throw new Error(n);return r.json()}",
"""// 자료는 이 파일 안에 들어 있다. 아래쪽 자료는 읽히는 대로 가져온다
const loaded=new Promise(r=>document.readyState==='loading'?addEventListener('DOMContentLoaded',r):r());
async function get(n){if(!['shops','places'].includes(n))await loaded;return JSON.parse($('d-'+n).textContent)}""")
a=s.index("function prep(a){");b=s.index("let names={};")
s=s[:a]+"""const AB='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_',AI={};[...AB].forEach((c,i)=>AI[c]=i);
function dec(t){const o=[];let v=0,m=1;for(const c of t){const d=AI[c];v+=(d&31)*m;if(d>31)m*=32;else{o.push(v%2?-(v+1)/2:v/2);v=0;m=1}}return o}
function prep(a){return a.map(([k,n,rings])=>{
  let x0=9,y0=9,x1=-9,y1=-9;
  const l=rings.map(q=>{const r=dec(q),o=new Float64Array(r.length);let a=0,b=0;for(let i=0;i<r.length;i+=2){a+=r[i];b+=r[i+1];const x=o[i]=MX(a/1e5),y=o[i+1]=MY(b/1e5);x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}return o});
  return {l,x0,y0,x1,y1,k,n};
})}
"""+s[b:]
R('</body>',tag('areas',pack('areas'))+tag('roads',pack('roads'))+tag('buildings',packb())+'</body>')
R("base.buildings=prep(await get('buildings'))","base.buildings=prepB(await get('buildings'))")
R("let names={};","function prepB(t){let sx=0,sy=0;return prep(t.split('.').map(q=>{const r=dec(q);r[0]+=sx;r[1]+=sy;sx=r[0];sy=r[1];let a=0,b=0;for(let i=2;i<r.length;i+=2){a-=r[i];b-=r[i+1]}r.push(a,b);return[0,'',[r]]}))}\nlet names={};")
s=s.replace("const r=dec(q),o","const r=typeof q==='string'?dec(q):q,o")
open(D+'../index.html','w',encoding='utf-8').write(s);n=len(s.encode());print(n,'bytes')
assert n<950000,'미리보기는 100만 바이트에서 잘린다'
