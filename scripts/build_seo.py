"""Render public data into crawlable HTML at deployment time."""
import json,re,html
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'_site'
def esc(value): return html.escape(str(value),quote=True)
def render(path, body):
    source=(ROOT/path/'index.html').read_text(encoding='utf-8')
    dest=OUT/path/'index.html'
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(re.sub(r'<!-- SNAPSHOT_START -->.*?<!-- SNAPSHOT_END -->',lambda _:body,source,flags=re.S),encoding='utf-8')
def main():
    data=json.loads((ROOT/'data/live.json').read_text(encoding='utf-8'))
    stamp=data.get('updatedAt')
    status='<p>Last collection attempt: '+esc(stamp or 'not yet run')+'. Search coverage is partial.</p>'
    if data.get('warnings'):status+='<p>Some sources failed; earlier values may be stale.</p>'
    rows=sorted((r for r in data.get('repositories',[]) if r.get('status') in ('public','archived')),key=lambda r:-int(r.get('stars',0)))[:100]
    body=status
    if rows:
        body+='<div class="scroll"><table><thead><tr><th>Rank</th><th>Repository</th><th>Stars</th><th>Forks</th><th>Change</th><th>Status</th></tr></thead><tbody>'
        for i,r in enumerate(rows,1):
            body+='<tr>'+''.join('<td>'+esc(v)+'</td>' for v in (i,r['name'],r['stars'],r['forks'],r.get('delta') if r.get('delta') is not None else 'Unknown',r['status']))+'</tr>'
        body+='</tbody></table></div>'
    else:body+='<p>No public rows collected yet.</p>'
    render('leaderboard',body+'<p><a href="../#live">Interactive leaderboard and filters</a></p>')
    body=status+'<h2>Collected public notices</h2>'
    for n in data.get('notices',[]):
        url=n.get('notice','')
        u=urlsplit(url)
        if u.scheme!='https' or u.netloc!='github.com' or not re.fullmatch(r'/github/dmca/blob/master/\d{4}/\d{2}/[\w.-]+\.md',u.path):continue
        body+='<article class="panel"><h3>'+esc(n['name'])+'</h3><p>'+esc(n['date'])+' · Network count: '+esc(n['count'] if n.get('count') is not None else 'Not reported')+'</p><a href="'+esc(url)+'">Public legal notice</a></article>'
    render('archive',body)
if __name__=='__main__':main()
