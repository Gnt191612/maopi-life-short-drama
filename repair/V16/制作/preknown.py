from prepart import *
def temp(name,whole,m):
 p=HERE/(name+'.json');dump(p,{'片段':whole,'补片':[str(f) for f in m],'核查':[]});go(p)
if __name__=='__main__':
 typ=sys.argv[1]
 if typ=='中':
  d=ROOT/'中段';files=[d/'镜66身份补片.json'];temp('中段双人66',[],files)
 elif typ=='前':
  d=ROOT/'前段';files=[d/'身份局部清单.json'];temp('前段人物',[],files)
