from realtime import *
def go():
    fol=D/'全片原速';pages=sorted(fol.glob('复看至*.jpg'));allrows=[]
    for p in pages:
        grid=cv2.imdecode(np.fromfile(p,'u1'),1)
        for im in np.split(grid,grid.shape[0]//120):
            cuts=np.split(im,5,axis=1);allrows.append(np.hstack([cv2.resize(cuts[i],(144,81)) for i in [0,2,4]]))
    for start in range(0,len(allrows),24):
        end=min(len(allrows),start+24);tiles=allrows[start:end].copy()
        while len(tiles)%3:tiles.append(np.zeros_like(tiles[0]))
        storeimg(fol/f'分场{start:03}.jpg',np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)]))
    print(len(allrows))
if __name__=='__main__':go()
