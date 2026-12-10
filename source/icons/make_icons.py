import urllib.parse, json
BUB=["..OOOOOO..",".OFFFFFSO.","OFHHFFFFSO","OFHFFFFFSO","OFFFFFFFSO",".OSSFFSSO.","..OOFSOO..","....OSO...",".....O....",".........."]
HAT=["...OOOO...","..OHFFSO..","..OFFFSO..","..OFFFSO..","OOOBBBBOOO","OHFFFFFFSO",".OSSSSSSO.","..OOOOOO..","..........",".........."]
AMBER=dict(O="#1a110a",H="#fff3dc",F="#d9b98a",S="#9c7448")
NOIR=dict(O="#050505",H="#bdb8b0",F="#7a7670",S="#45423e",B="#c9a97c")
def svg(rows,pal):
    r="".join(f"<rect x='{x}' y='{y}' width='1' height='1' fill='{pal[c]}'/>" for y,row in enumerate(rows) for x,c in enumerate(row) if c!='.')
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10' shape-rendering='crispEdges'>{r}</svg>"
def uri(s): return "data:image/svg+xml,"+s.replace("#","%23").replace("<","%3C").replace(">","%3E")
json.dump({"me":uri(svg(BUB,AMBER)),"v":uri(svg(HAT,NOIR))},open("uris.json","w"))
# preview big
for n,rows,pal in [("me",BUB,AMBER),("v",HAT,NOIR)]:
    open(f"{n}.svg","w").write(svg(rows,pal))
print(len(uri(svg(BUB,AMBER))),len(uri(svg(HAT,NOIR))))
