#!/usr/bin/env python3
"""약관 초안(보관 폴더)에서 공개용 쪽을 만든다.
- 유료판(기본): legal/ 에서 다섯 쪽. 무료판(--free): legal-free/ 에서 네 쪽(특정상거래법 표기 없음, 있으면 지움).
- 통계 부분은 앱에 통계가 들어갈 때까지 뺀다(--with-stats 로 넣음).
- 판매자 값은 tools/values.txt 에서 읽는다. 값은 화면에 찍지 않는다.
쓰는 법: python3 tools/build.py [--free] [--with-stats] [--date 2027年1月5日] [--year 2027] [--size 約300MB]
"""
import re,sys,os,html
A=sys.argv[1:]
FREE='--free' in A
SRC=os.environ.get('LEGAL_SRC') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','komaji-ios-assets','next','legal-free' if FREE else 'legal','')
OUT=os.path.join(os.path.dirname(__file__),'..')
PAGES=['index','support','privacy','terms']+([] if FREE else ['tokushoho'])
def opt(k,d=None):
    return A[A.index(k)+1] if k in A else d
V={}
p=os.path.join(os.path.dirname(__file__),'values.txt')
if os.path.exists(p):
    for l in open(p,encoding='utf-8'):
        if '=' in l and not l.startswith('#'):
            k,v=l.rstrip('\n').split('=',1); V[k.strip()]=v.strip()
mail=V.get('메일','')
if not mail: sys.exit('values.txt 에 메일이 없다')
ONREQ='ご請求があれば、遅滞なく電子メールで開示します。'
name=html.escape(V.get('판매자이름','')) or None
addr=html.escape(V.get('주소','')) or '\0DROP\0'
tel=html.escape(V.get('전화','')) or '\0DROP\0'
mail=html.escape(mail)
PARTY=name or '「コマジ 日本編」の'+('提供者' if FREE else '販売者')
NAMECELL=name or ONREQ
def fill(t):
    def r(m):
        k=m.group(1)
        if k.startswith('販売者名'): return '\0NAME\0'
        if k.startswith('代表者') : return '\0DROP\0'
        if k.startswith('住所'): return addr
        if k.startswith('電話番号'): return tel
        if k.startswith('お問い合わせ用メール'): return mail
        if k.startswith('制定日'): return opt('--date') or m.group(0)
        if k.startswith('公開年'): return opt('--year','2027')  # 출시 해(오너 결정 2027-01-01)
        if k.startswith('必要な空き容量'): return opt('--size') or m.group(0)
        if k.startswith('App Storeに登録する商品名'): return 'つづき（第5話〜第12話）'
        if k.startswith('国名'): return opt('--countries') or m.group(0)
        return m.group(0)
    t=re.sub(r'<mark>【要記入：([^】]*)】</mark>',r,t)
    t=re.sub(r'<div><dt>[^<]*</dt><dd>\0DROP\0</dd></div>\n?','',t)
    # 문장 속(当方 정의)과 저작권 줄은 호칭, 표 칸은 이름 또는 «청구 시 개시»
    t=re.sub(r'<dd>\0NAME\0</dd>','<dd>'+NAMECELL+'</dd>',t)
    return t.replace('\0NAME\0',PARTY)
def nostats(k,t):
    if k=='privacy':
        t=re.sub(r'<li>本アプリを良くするために、個人を直接特定しないプレイ統計.*?</li>\n','',t)
        # 통계 절은 다음 절 제목 앞까지다(다음 절 이름에 기대지 않는다)
        a=t.index('<h2 id="stats">'); b=t.index('<h2>',a); t=t[:a]+t[b:]
        t=re.sub(r'<p>プレイ統計を受け取るGoogleには.*?</p>\n','',t)
        t=t.replace('統計とお問い合わせを見られる人','お問い合わせを見られる人')
        t=t.replace('プレイ統計について気になる保護者の方は、「設定」で送信を止めてください。','')
        n=[0]
        def ren(m):
            n[0]+=1; return '<h2>%d. '%n[0]
        t=re.sub(r'<h2>\d+\. ',ren,t)
        assert '統計' not in t and 'Google' not in t, '통계 흔적이 남음'
    if k=='support':
        t=re.sub(r'<h3>プレイ統計の送信を止めたい</h3>\n<p>.*?</p>\n','',t)
        assert '統計' not in t
    return t
def unverified(k,t):
    # 실기로 확인하지 못한 아이클라우드 지우기 절차는 애플 안내로 돌린다
    return re.sub(r'iCloudの記録を消す手順：<mark>【要記入：実機で確かめた手順】</mark>','iCloudに残った記録を消す方法は、準備ができしだいこのページでお知らせします。',t)
left=0
for k in PAGES:
    t=open(SRC+k+'.html',encoding='utf-8').read()
    if '--with-stats' not in A: t=nostats(k,t)
    t=fill(unverified(k,t))
    m=re.findall(r'【要記入：([^】]*)】',t)
    left+=len(m)
    for x in m: print(k,'남은 빈칸:',x)
    # 맨 아래 저작권 줄은 랩 이름으로 적는다(오너 결정 2027-01-01). 제공자 칸과 첫 문장의 이름은 그대로다.
    t=re.sub(r'(<p class="copy">© [^ <]+ )[^<]*(</p>)',r'\1AIUEO Labs\2',t)
    # 쪽 사이 고리는 .html 없이 건다(깃허브 페이지가 확장자 없는 주소도 같은 쪽으로 보여 준다). 바깥 주소는 안 건드린다.
    t=re.sub(r'href="index\.html"','href="./"',t)
    t=re.sub(r'href="([a-z]+)\.html"',r'href="\1"',t)
    open(os.path.join(OUT,k+'.html'),'w',encoding='utf-8').write(t)
if FREE:
    p=os.path.join(OUT,'tokushoho.html')
    if os.path.exists(p): os.remove(p)
print('남은 빈칸',left,'개 · 판매자 이름', '있음' if name else '없음(청구 시 개시)')
