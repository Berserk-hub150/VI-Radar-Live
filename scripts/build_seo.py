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

def porting_snapshot(data, lang):
    # Selected project families only; never imply all search matches are PC ports.
    pattern=re.compile(r'^(?:victory(?:[-_].*)?|cgbj(?:[-_].*)?|scarlettport|xbox2windows|foxhound|whiplash(?:[-_].*)?|nvictory|revictory)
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
    render('gta-6-pc-porting',porting_snapshot(data,'en'))
    render('it/gta-6-pc-porting',porting_snapshot(data,'it'))
if __name__=='__main__':main()
,re.I)
    rows=sorted((r for r in data.get('repositories',[]) if pattern.fullmatch(r.get('name','').split('/')[-1])),key=lambda r:-int(r.get('stars',0)))[:20]
    italian=lang=='it'
    label='Ultimo tentativo di raccolta' if italian else 'Last collection attempt'
    body='<p>'+label+': '+esc(data.get('updatedAt') or '—')+'.</p>'
    if data.get('warnings'):body+='<p>'+('Raccolta parziale: alcuni dati potrebbero non essere aggiornati.' if italian else 'Partial collection: earlier data may be stale.')+'</p>'
    if not rows:return body+'<p>'+('Nessuna corrispondenza nella raccolta corrente.' if italian else 'No matching records in the current collection.')+'</p>'
    headers=['Repository','Stelle','Fork','Stato GitHub'] if italian else ['Repository','Stars','Forks','GitHub status']
    body+='<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
    for r in rows:
        body+='<tr>'+''.join('<td>'+esc(v)+'</td>' for v in (r['name'],r['stars'],r['forks'],r['status']))+'</tr>'
    return body+'</tbody></table></div><p>'+('Le stelle non attestano prestazioni o sicurezza.' if italian else 'Stars do not establish performance or safety.')+'</p>'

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
