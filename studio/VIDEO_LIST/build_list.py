"""Rebuild BRAINQUAKE_VIDEOS.xlsx and .csv.
python3 build_list.py posts.json [youtube.json]
posts.json   = answer of vidiq_social_post_list (from 2026-12-10 to at most 100 days later, statuses scheduled, draft, completed, failed, submitted, inProgress, reconciliationRequired; limit 50) - free
youtube.json = answer of vidiq_user_videos (5 credits, optional). Without it the last known YouTube times in state.json are used."""
import json,sys,os,csv
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter as L
H=os.path.dirname(os.path.abspath(__file__));B=ZoneInfo('Europe/Berlin');NOW=datetime.now(timezone.utc)
C=json.load(open(H+'/videos.json'));P=H+'/state.json';ST=json.load(open(P)) if os.path.exists(P) else {'yt':{},'posts':{}}
T=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')) if s else None
if len(sys.argv)>2:
    for v in json.load(open(sys.argv[2]))['videos']:ST['yt'][v['videoId']]={'at':v['scheduledPublishAt'] or v['publishedAt'],'title':v['title']}
seen={}
for d in json.load(open(sys.argv[1]))['destinations']:
    if d['status']!='cancelled':seen.setdefault(d['postId'][:8],{})[d['platform']]={k:d[k] for k in('status','scheduledFor','completedAt','postUrl','platformPostId')}|{'text':d['text'][:60]}
for k,v in seen.items():
    o=ST['posts'].get(k,{});new=dict(o);new.update(v)
    for p in list(new):   # a scheduled entry that vidIQ no longer lists was cancelled
        if p not in v and new[p]['status']!='completed':del new[p]
    ST['posts'][k]=new
json.dump(ST,open(P,'w'),indent=1,ensure_ascii=False)
R=[];PL=[('INSTAGRAM','Instagram'),('TIKTOK','TikTok'),('FACEBOOK_PAGES','Facebook')]
fmt=lambda t:t.astimezone(B).strftime('%-d %b, %H:%M')
def row(k,name,length,post,ytid,note,at=None):
    soc=[T(post[p]['scheduledFor'] or post[p]['completedAt']) for p,_ in PL if p in post];yt=T(ST['yt'].get(ytid,{}).get('at')) if ytid else None
    if ytid and not yt:yt=T(post['YOUTUBE'].get('scheduledFor')) if post.get('YOUTUBE') else None
    if ytid and not yt:yt=at or (min(soc) if soc else None)   # upload time is not the public time
    main=min(soc) if soc else (at or yt)
    if not main:return
    cell={};cell['YouTube']=('https://www.youtube.com/watch?v='+ytid) if ytid else ('Uploads '+datetime.fromisoformat(C['youtube_upload_day'][k]).strftime('%-d %b') if k in C['youtube_upload_day'] else 'Not posted')
    for p,n in PL:
        d=post.get(p)
        cell[n]='Not posted' if not d else d['postUrl'] or ('Scheduled' if d['status']=='scheduled' else 'Check' if d['status'] in('reconciliationRequired','failed') else 'In progress')
        if not post and 'not in my records' in note:cell[n]='No record' if n!='Facebook' else 'Not posted'
    if not ytid and k in C['youtube_upload_day'] and not yt:yt=main
    live=main<=NOW and (not yt or yt<=NOW);st='Live' if live else 'Partly live' if main<=NOW or (yt and yt<=NOW) else 'Scheduled'
    if any(v=='Check' for v in cell.values()):st='Check'
    R.append(dict(at=main,name=name,type='Long' if name.startswith('LONG') else 'Short',length=length,status=st,yt=yt,note=note,**cell))
done=set();AT={e['id']:T(e['at']) for e in C['extra'] if e.get('at')}
for k,post in ST['posts'].items():
    if k in C['skip']:continue
    n=C['names'].get(k) or [next(iter(post.values()))['text'].split('\n')[0],''];row(k,n[0],n[1],post,(post.get('YOUTUBE') or {}).get('platformPostId'),C['notes'].get(k,''),AT.get(k));done.add(k)
for e in C['extra']:
    if e.get('id') in done:continue
    row(e.get('id',''),e['name'],e['length'],{},e.get('youtube'),e.get('note',''),T(e.get('at')))
R.sort(key=lambda r:r['at'])
W=Workbook();F='Arial';HF=Font(name=F,bold=True,color='FFFFFF',size=11);HB=PatternFill('solid',fgColor='080B12');line=Border(bottom=Side(style='thin',color='D9DEE5'))
def head(s,r,cols,wid):
    for i,(c,w) in enumerate(zip(cols,wid),1):
        x=s.cell(r,i,c);x.font=HF;x.fill=HB;x.alignment=Alignment(vertical='center',wrap_text=True);s.column_dimensions[L(i)].width=w
    s.row_dimensions[r].height=30
s=W.active;s.title='All videos';s['A1']='BRAINQUAKE: all videos';s['A1'].font=Font(name=F,bold=True,size=16)
s['A2']='Updated '+NOW.astimezone(B).strftime('%-d %B %Y, %H:%M')+' (Berlin). All times are Berlin time. YouTube links of scheduled videos open once the video is public.';s['A2'].font=Font(name=F,size=10,color='5A6472')
h=5;cols=['Day','Date','Time','Video','Type','Length','Status','YouTube goes public','YouTube','Instagram','TikTok','Facebook','Note'];head(s,h,cols,[7,13,8,42,8,9,12,19,17,14,14,14,58]);n=h+len(R)
for i,(t,f) in enumerate((('Videos',f'=COUNTA(D{h+1}:D{n})'),('Live',f'=COUNTIF(G{h+1}:G{n},"Live")'),('Scheduled',f'=COUNTIF(G{h+1}:G{n},"Scheduled")'),('Long',f'=COUNTIF(E{h+1}:E{n},"Long")'))):
    a=s.cell(3,[1,4,7,9][i]);b=s.cell(3,[2,5,8,10][i]);a.value=t;b.value=f;a.font=Font(name=F,bold=True);b.font=Font(name=F,bold=True);b.alignment=Alignment(horizontal='left')
    if i==1:a.alignment=Alignment(horizontal='right')
for i,r in enumerate(R,h+1):
    t=r['at'].astimezone(B).replace(tzinfo=None);y=r['yt'].astimezone(B).replace(tzinfo=None) if r['yt'] else 'No YouTube'
    for j,v in enumerate([t.strftime('%a'),t.replace(hour=0,minute=0,second=0,microsecond=0),t.time().replace(second=0,microsecond=0),r['name'].replace('LONG: ',''),r['type'],r['length'],r['status'],y,r['YouTube'],r['Instagram'],r['TikTok'],r['Facebook'],r['note']],1):
        x=s.cell(i,j);x.font=Font(name=F,size=11);x.border=line;x.alignment=Alignment(vertical='center',horizontal='left',wrap_text=j in(4,13))
        if isinstance(v,str) and v.startswith('http'):x.value='Open video';x.hyperlink=v;x.font=Font(name=F,size=11,color='0563C1',underline='single')
        else:x.value=v
        if 9<=j<=12 and not str(v).startswith('http'):x.font=Font(name=F,size=11,color='6B7480')
    s.cell(i,2).number_format='d mmm yyyy';s.cell(i,3).number_format='hh:mm';s.cell(i,8).number_format='d mmm, hh:mm';s.row_dimensions[i].height=22 if len(r['note'])<62 else 32
for w,c in(('Live','C9F0D3'),('Scheduled','D6E8FF'),('Partly live','FFF0C2'),('Check','FFD5CC')):s.conditional_formatting.add(f'G{h+1}:G{n}',FormulaRule(formula=[f'$G{h+1}="{w}"'],fill=PatternFill('solid',bgColor=c)))
s.freeze_panes=f'E{h+1}';s.auto_filter.ref=f'A{h}:M{n}'
def simple(title,cols,wid,rows,sub,dates=False):
    q=W.create_sheet(title);q['A1']=title;q['A1'].font=Font(name=F,bold=True,size=16);q['A2']=sub;q['A2'].font=Font(name=F,size=10,color='5A6472');head(q,4,cols,wid)
    for i,r in enumerate(rows,5):
        for j,v in enumerate(r,1):
            x=q.cell(i,j,datetime.fromisoformat(v) if dates and j==1 else v);x.font=Font(name=F,size=11);x.border=line;x.alignment=Alignment(vertical='center',horizontal='left',wrap_text=True)
            if dates and j==1:x.number_format='d mmm yyyy'
        q.row_dimensions[i].height=22
    q.freeze_panes='A5'
simple("What's new",['Added','Video','What changed','Where it stands'],[14,44,42,46],C['whats_new'],'Newest first',True)
simple('Not scheduled yet',['Video','Length','Status','What it needs'],[56,10,24,44],C['waiting'],'Finished, in preview or only planned')
for q in W:q.sheet_view.showGridLines=False;q.page_setup.orientation='landscape';q.page_setup.fitToWidth=1;q.page_setup.fitToHeight=0;q.sheet_properties.pageSetUpPr.fitToPage=True
W.save(H+'/BRAINQUAKE_VIDEOS.xlsx')
with open(H+'/BRAINQUAKE_VIDEOS.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(cols)
    for r in R:
        t=r['at'].astimezone(B);w.writerow([t.strftime('%a'),t.strftime('%Y-%m-%d'),t.strftime('%H:%M'),r['name'].replace('LONG: ',''),r['type'],"'"+r['length'] if 0 else r['length'],r['status'],r['yt'].astimezone(B).strftime('%Y-%m-%d %H:%M') if r['yt'] else '',r['YouTube'],r['Instagram'],r['TikTok'],r['Facebook'],r['note']])
print(len(R),'videos');[print(fmt(r['at']),'|',r['name'],'|',r['status'],'| YT',fmt(r['yt']) if r['yt'] else '-','|',*(str(r[c])[:24] for c in('YouTube','Instagram','TikTok','Facebook'))) for r in R]
