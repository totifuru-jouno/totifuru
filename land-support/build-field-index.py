"""既存の data-five/index.js と地区JSからGPS検索用の索引を生成する。既存ファイルは変更しない。"""
import json,re, pathlib, math
root=pathlib.Path(__file__).resolve().parent
src=root/'data-five'
def extract(path,prefix,suffix):
    s=path.read_text(encoding='utf-8-sig').strip()
    if not s.startswith(prefix): raise ValueError(str(path))
    s=s[len(prefix):].rstrip(';').strip()
    if suffix:
        if not s.endswith(suffix): raise ValueError(str(path))
        s=s[:-len(suffix)]
    return json.loads(s)
cat=extract(src/'index.js','window.LAND_INDEX=','')
areas={}
for t in cat['towns']:
    for a in t['areas']:
        d=extract(src/(a['id']+'.js'),'window.receiveLandChunk(',')')
        if (d['id'],d['code'],len(d['features']))!=(a['id'],t['code'],a['count']): raise ValueError(a['id'])
        b=[math.inf,math.inf,-math.inf,-math.inf]
        for f in d['features']:
            g=f['geometry']; ps=[g['coordinates']] if g['type']=='Polygon' else g['coordinates'] if g['type']=='MultiPolygon' else []
            if not ps: raise ValueError(a['id'])
            for poly in ps:
                for ring in poly:
                    for p in ring:
                        x,y=p[:2]
                        if not (math.isfinite(x) and math.isfinite(y) and -180<=x<=180 and -90<=y<=90): raise ValueError(a['id'])
                        b=[min(b[0],x),min(b[1],y),max(b[2],x),max(b[3],y)]
        if not all(map(math.isfinite,b)): raise ValueError(a['id'])
        areas[a['id']]=b
out=root/'field-area-index.json'
tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps({'version':cat['version'],'areas':areas},ensure_ascii=False,separators=(',',':')),encoding='utf-8');tmp.replace(out)
print(f'{out}: {len(areas)} 地区')
