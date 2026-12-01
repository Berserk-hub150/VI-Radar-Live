"""Collect public GitHub metadata and published legal notices; never download project code."""
import datetime as dt
import json, os, re, urllib.request, urllib.parse, urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data'/'live.json'
TOKEN=os.environ.get('GITHUB_TOKEN','')
NOW=dt.datetime.now(dt.timezone.utc)
STAMP=NOW.isoformat(timespec='seconds')
QUERIES=['"GTA VI" in:name,description,topics stars:>=5','"GTA 6" in:name,description,topics stars:>=5','gta6 in:name,description,topics stars:>=5','gtavi in:name,description,topics stars:>=5']

def api(path, params=None, raw=False):
    url='https://api.github.com/'+path
    if params: url+='?'+urllib.parse.urlencode(params)
    headers={'Accept':'application/vnd.github.raw+json' if raw else 'application/vnd.github+json','User-Agent':'VI-Radar','X-GitHub-Api-Version':'2022-11-28'}
    if TOKEN: headers['Authorization']='Bearer '+TOKEN
    with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30) as resp:
        return resp.read().decode() if raw else json.load(resp)

def record(item, old=None):
    stars=int(item['stargazers_count']); old=old or {}
    history=old.get('history',[])
    if not history or history[-1]['stars']!=stars or history[-1]['date'][:10]!=STAMP[:10]:
        history=(history+[{'date':STAMP,'stars':stars}])[-336:]
    return {'id':item['id'],'name':item['full_name'],'stars':stars,'forks':int(item['forks_count']), 'status':'archived' if item.get('archived') else 'public','checkedAt':STAMP,'history':history,'delta':stars-old['stars'] if 'stars' in old else None,'fork':bool(item.get('fork'))}

def update(old):
    previous={str(r['id']):r for r in old.get('repositories',[])}; found={}; warnings=[]
    for q in QUERIES:
        try:
            result=api('search/repositories',{'q':q,'sort':'stars','order':'desc','per_page':100})
            for item in result['items']:
                key=str(item['id']); found[key]=record(item,previous.get(key))
            if result.get('incomplete_results'): warnings.append('Search returned partial results.')
        except Exception as e: warnings.append('Search: '+str(e))
    for key,p in previous.items():
        if key in found: continue
        try: found[key]=record(api('repositories/'+key),p)
        except urllib.error.HTTPError as e:
            status={404:'unavailable',451:'legal restriction'}.get(e.code,'unknown')
            found[key]={**p,'status':status,'checkedAt':STAMP,'delta':None}
            if e.code not in (404,451): warnings.append('Repository check HTTP '+str(e.code))
        except Exception as e:
            found[key]={**p,'status':'unknown','delta':None}; warnings.append('Repository check: '+str(e))
    notices={n['notice']:n for n in old.get('notices',[])}
    month=NOW
    for offset in range(3):
        folder=month.strftime('%Y/%m')
        try:
            files=api('repos/github/dmca/contents/'+folder)
            for f in files:
                name=f['name']; path=f['path']; url=f'https://github.com/github/dmca/blob/master/{path}'
                if not re.search(r'(take.?two|rockstar|gta.?vi|gta.?6|grand.?theft)',name,re.I) or not name.endswith('.md') or url in notices: continue
                raw=api('repos/github/dmca/contents/'+path,raw=True)
                if not re.search(r'\b(?:Grand Theft Auto\s*(?:VI|6)|GTA\s*(?:VI|6))\b',raw,re.I): continue
                notices[url]={'name':name.removesuffix('.md'),'owner':'Published GitHub DMCA record','date':name[:10],'count':None,'notice':url}
        except Exception as e: warnings.append('DMCA '+folder+': '+str(e))
        month=month.replace(day=1)-dt.timedelta(days=1)
    return {'updatedAt':STAMP,'repositories':sorted(found.values(),key=lambda r:(-r['stars'],r['name'])),'notices':sorted(notices.values(),key=lambda n:n['date'],reverse=True),'warnings':list(dict.fromkeys(warnings))}

if __name__=='__main__':
    old=json.loads(OUT.read_text()) if OUT.exists() else {}
    result=update(old)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(f"Tracked {len(result['repositories'])} repositories and {len(result['notices'])} notices; {len(result['warnings'])} warnings")
