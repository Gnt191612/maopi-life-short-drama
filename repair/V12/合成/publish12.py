from compose12 import *
def main():
    folder=Path(sys.argv[1]).resolve();assert folder.parent==BASE and folder.name.startswith('合片_')
    name=sys.argv[2];assert Path(name).name==name and name.endswith('_V12.mp4')
    report=json.loads((folder/'发行核验.json').read_text('utf8'));src=folder/'工作成片.mp4'
    assert report['完整音画解码通过'] and report['全片帧数']==FRAMES and digest(src)==report['V12文件校验'] and digest(MOVIE)==report['V11文件校验']==SHA
    final=ROOT/'成片';final.mkdir(exist_ok=True);dst=final/name
    if not dst.exists():
        try:os.link(src,dst)
        except OSError:
            if not dst.exists():
                temp=final/(name+f'.{os.getpid()}.tmp');assert not temp.exists()
                with src.open('rb') as f,temp.open('xb') as g:shutil.copyfileobj(f,g,2**20)
                assert digest(temp)==report['V12文件校验'];temp.rename(dst)
    assert dst.is_file() and digest(dst)==report['V12文件校验'];print(str(dst.resolve()),dst.stat().st_size,report['V12文件校验'],flush=True)
if __name__=='__main__':main()
