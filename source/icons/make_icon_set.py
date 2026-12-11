# 介面 icon：結論（可以／不可以／視情況）、依據標籤（法條／函釋／案例／提醒）、複製按鈕。8×8 格，outline() 自動補外框。
import json
def outline(rows):
    g=[list(r) for r in rows];H=len(g);W=len(g[0])
    o=[r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x]=='.':
                for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                    X,Y=x+dx,y+dy
                    if 0<=X<W and 0<=Y<H and g[Y][X] not in '.O':o[y][x]='O';break
    return ["".join(r) for r in o]
I={}
I['ok']=(["........","......F.",".....FS.",".F..FS..",".SFFS...","..SS....","........","........"],dict(O="#0d160a",F="#a9c79a",S="#5f7d52"))
I['no']=(["........",".FS..FS.","..FSFS..","...FS...","..FSFS..",".FS..FS.","........","........"],dict(O="#1f0907",F="#e08474",S="#8e4136"))
I['maybe']=(["...FF...","..FFFS..","..FOOS..",".FFOOFS.",".FFFFFS.","FFFOOFFS","SSSSSSSS","........"],dict(O="#1a1006",F="#e2be72",S="#9c7a38"))
I['law']=(["........",".FFFFFS.",".FPPPFS.",".FFFFFS.",".FFFFFS.",".FFFFFS.",".WWWWWW.","........"],dict(O="#140b05",F="#8e5e3c",S="#5a3a24",P="#e6c98e",W="#e8dcc4"))
I['letter']=(["........",".WWWWO..",".WLLWDO.",".WWWWWS.",".WLLLWS.",".WWWWWS.",".WLLWWS.","........"],dict(O="#140f09",W="#e8dcc4",D="#b8a27a",S="#a8916c",L="#7a6a52"))
I['case']=([".F......","FFF.....",".FFS....","..SSH...",".....H..","......H.","BBBBS...","........"],dict(O="#120a05",F="#9a6842",S="#5a3a24",H="#d9b98a",B="#6e4a30"))
I['ask']=(["..FFFF..",".FFSSFF.",".FS..FS.",".....FS.","....FS..","...FS...","........","...FS..."],dict(O="#140f09",F="#a8916c",S="#6e5c44"))
I['disc']=(["..FFFF..",".FFWWFS.",".FFFFFS.",".FFWWFS.",".FFWWFS.",".FFWWFS.","..SSSS..","........"],dict(O="#140f09",F="#a8916c",S="#6e5c44",W="#f0e6d2"))
I['copy']=(["..OOOOOO","..ODDDSO","OOOOODSO","OWWSODSO","OWLSODSO","OWWSOOOO","OSSSO...","OOOOO..."],dict(O="#140f09",W="#e8dcc4",D="#a8916c",S="#8a7656",L="#7a6a52"))
def svg(rows,pal):
    r="".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{pal[c]}'/>" for y,row in enumerate(rows) for x,c in enumerate(row) if c!='.')
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 8' shape-rendering='crispEdges'>{r}</svg>"
def uri(s): return "data:image/svg+xml,"+s.replace("#","%23").replace("<","%3C").replace(">","%3E")
out={}
for k,(rows,pal) in I.items():
    rr=outline(rows);out[k]=uri(svg(rr,pal));print(k);print("\n".join(rr))
B=[".OOOOOO.","OFFFFFFO","OFFFFFSO","OFFFFFSO","OFFFFFSO",".OSSSSO.","..OSOO..","...O...."]
HAT=["..OOOO..",".OHFFSO.",".OFFFSO.","OOBBBBOO","OFFFFFSO",".OSSSSO.","..OOOO..","........"]
out['me']=uri(svg(B,dict(O="#1a110a",F="#d9b98a",S="#9c7448")))
out['v']=uri(svg(HAT,dict(O="#050505",H="#bdb8b0",F="#7a7670",S="#45423e",B="#c9a97c")))
json.dump(out,open('set.json','w'))
