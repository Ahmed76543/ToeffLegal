import os,re,json,glob,collections,sys
from html.parser import HTMLParser
R=sys.argv[1]
class P(HTMLParser):
    def __init__(s):
        super().__init__();s.t=collections.defaultdict(list);s.ids=[];s.ti='';s.inti=False;s.h1=0;s.imgnoalt=0;s.ld=[];s.inld=False;s.links=[];s.stack=[]
    def handle_starttag(s,tag,a):
        a=dict(a)
        if 'id' in a:s.ids.append(a['id'])
        if tag=='title':s.inti=True
        if tag=='h1':s.h1+=1
        if tag=='img' and 'alt' not in a:s.imgnoalt+=1
        if tag=='meta' and a.get('name')=='description':s.t['desc'].append(a.get('content',''))
        if tag=='link' and a.get('rel')=='canonical':s.t['canon'].append(a.get('href'))
        if tag=='script' and a.get('type')=='application/ld+json':s.inld=True;s.ld.append('')
        if tag=='a' and a.get('href'):s.links.append(a['href'])
        if tag=='meta' and a.get('name')=='robots':s.t['robots'].append(a.get('content'))
    def handle_endtag(s,tag):
        if tag=='title':s.inti=False
        if tag=='script':s.inld=False
    def handle_data(s,d):
        if s.inti:s.ti+=d
        if s.inld:s.ld[-1]+=d
issues=collections.defaultdict(list);titles=collections.defaultdict(list);descs=collections.defaultdict(list)
pages=[p for p in glob.glob(R+'/**/*.html',recursive=True)]
txt_ss=[]
for f in pages:
    rel=os.path.relpath(f,R).replace(os.sep,'/')
    s=open(f,encoding='utf-8').read();p=P();p.feed(s)
    if 'ß' in re.sub(r'<script.*?</script>','',s,flags=re.S):txt_ss.append(rel)
    if re.search(r'TöffCheck|Lorem|TODO|\[Vorname|\[Datum',s):issues['placeholder'].append(rel)
    if not p.ti.strip():issues['no title'].append(rel)
    elif len(p.ti)>70:issues['long title(%d)'%len(p.ti)].append(rel) if False else issues['title>70'].append((rel,len(p.ti)))
    titles[p.ti].append(rel)
    noindex=any('noindex' in (x or '') for x in p.t['robots'])
    if not noindex:
        if not p.t['desc']:issues['no desc'].append(rel)
        else:
            d=p.t['desc'][0];descs[d].append(rel)
            if len(d)>165:issues['desc>165'].append((rel,len(d)))
            if len(d)<70:issues['desc<70'].append((rel,len(d)))
        if not p.t['canon']:issues['no canonical'].append(rel)
        else:
            exp='https://toefflegal.ch/'+rel.replace('index.html','')
            if p.t['canon'][0]!=exp:issues['canon mismatch'].append((rel,p.t['canon'][0]))
    if p.h1!=1 and rel!='index.html':issues['h1 count'].append((rel,p.h1))
    if p.imgnoalt:issues['img no alt'].append(rel)
    d=[x for x,c in collections.Counter(p.ids).items() if c>1]
    if d:issues['dup id'].append((rel,d))
    for j in p.ld:
        try:json.loads(j)
        except Exception as e:issues['bad jsonld'].append(rel)
    for u in p.links:
        if re.match(r'(https?:|mailto:|#|javascript:)',u) or '${' in u:continue
        u=u.split('#')[0].split('?')[0]
        t=os.path.normpath(R+u) if u.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(f),u))
        if u.endswith('/') or u=='' : continue
        if not os.path.exists(t):issues['broken link'].append((rel,u))
for t,l in titles.items():
    if len(l)>1:issues['dup title'].append((t[:60],len(l)))
for t,l in descs.items():
    if len(l)>1:issues['dup desc'].append((t[:60],len(l)))
sm=re.findall(r'<loc>https://toefflegal.ch/(.*?)</loc>',open(R+'/sitemap.xml',encoding='utf-8').read())
for u in sm:
    if not os.path.exists(os.path.join(R,u or 'index.html') if not u.endswith('/') else os.path.join(R,u,'index.html')):issues['sitemap missing'].append(u)
idx=set(u for u in sm)
for f in pages:
    rel=os.path.relpath(f,R).replace(os.sep,'/');r2=rel.replace('index.html','')
    if r2 not in idx and rel not in ('impressum.html','datenschutz.html','404.html'):issues['not in sitemap'].append(rel)
print('pages',len(pages),'sitemap',len(sm),'ß in:',txt_ss[:5])
for k,v in issues.items():print(k,len(v),v[:6])
