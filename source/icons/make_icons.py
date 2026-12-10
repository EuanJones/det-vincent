# 對話 icon：8×8 格，一格＝背景格（K/2）。輸出 me.svg、vincent.svg 與 CSS 用 data URI（uris.json）
import json
BUB=[".OOOOOO.","OFFFFFFO","OFFFFFSO","OFFFFFSO","OFFFFFSO",".OSSSSO.","..OSOO..","...O...."]
HAT=["..OOOO..",".OHFFSO.",".OFFFSO.","OOBBBBOO","OFFFFFSO",".OSSSSO.","..OOOO..","........"]
AMBER=dict(O="#1a110a",F="#d9b98a",S="#9c7448")
NOIR=dict(O="#050505",H="#bdb8b0",F="#7a7670",S="#45423e",B="#c9a97c")
def svg(rows,pal):
    n=len(rows)
    r="".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{pal[c]}'/>" for y,row in enumerate(rows) for x,c in enumerate(row) if c!='.')
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {n} {n}' shape-rendering='crispEdges'>{r}</svg>"
def uri(s): return "data:image/svg+xml,"+s.replace("#","%23").replace("<","%3C").replace(">","%3E")
if __name__=="__main__":
    json.dump({"me":uri(svg(BUB,AMBER)),"v":uri(svg(HAT,NOIR))},open("uris.json","w"))
    open("me.svg","w").write(svg(BUB,AMBER)); open("vincent.svg","w").write(svg(HAT,NOIR))
