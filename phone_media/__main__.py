import argparse,json,subprocess
from pathlib import Path
from .media import MediaCatalog
from .selection import choice

def selected_ids(text,candidates):
    mode,values=choice(text)
    if mode=='all':return [x['id'] for x in candidates]
    if mode in (None,'ambiguous') or len(values)!=1:raise ValueError('编号不明确，请重新选择')
    index=values[0]-1
    if not 0<=index<len(candidates):raise ValueError('编号不在当前候选列表')
    return [candidates[index]['id']]

def main():
    p=argparse.ArgumentParser(description='中文媒体库；只有play和显式apply才改变设备/文件')
    p.add_argument('--root',required=True);p.add_argument('--data',default='data')
    sub=p.add_subparsers(dest='action',required=True)
    sub.add_parser('scan').add_argument('--metadata',action='store_true')
    search=sub.add_parser('search');search.add_argument('query',nargs='?',default='');search.add_argument('--artist',default='')
    play=sub.add_parser('play');play.add_argument('--select',required=True)
    alias=sub.add_parser('alias');alias.add_argument('id');alias.add_argument('names')
    sub.add_parser('deduplicate').add_argument('--apply',action='store_true')
    sub.add_parser('restore').add_argument('--apply',action='store_true')
    a=p.parse_args();data=Path(a.data);data.mkdir(parents=True,exist_ok=True);cat=MediaCatalog(a.root,data)
    if a.action=='scan':result=cat.scan(metadata=a.metadata)
    elif a.action=='search':
        result=cat.search(a.query,{'artist':a.artist})[:10]
        (data/'candidates.json').write_text(json.dumps(result,ensure_ascii=False))
        result=[dict(x,number=i+1) for i,x in enumerate(result)]
    elif a.action=='play':
        candidates=json.loads((data/'candidates.json').read_text());rows=cat.by_ids(selected_ids(a.select,candidates))
        if not rows:raise ValueError('列表为空')
        subprocess.run(['mpv','--no-video','--',*[x['path'] for x in rows]],check=True);result={'played':len(rows)}
    elif a.action=='alias':cat.alias(a.id,a.names);result={'updated':a.id}
    elif not a.apply:result={'changed':False,'note':'未修改文件。请先备份并显式添加 --apply；只移动字节完全相同的文件，恢复也需 --apply。'}
    else:result=cat.prune_duplicates() if a.action=='deduplicate' else cat.restore_last()
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
