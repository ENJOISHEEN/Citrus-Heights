import calendar,math,re,json,sys,datetime as dt
from pathlib import Path
L='https://celestial.cable.comcast.com/knowledge/article-info/?query=240319165608377'
GROUPS=["Ashton, Brianna &amp; Joseph","Kevin, Daisy &amp; Josh","Kenneth, Justin &amp; Nancy","De-Jon &amp; Andrew","Albert &amp; Jayme"]
ZONES=["A Front &amp; Windows","B Sales Floor","C Register Area","D Back Room","E Restroom &amp; Supply"]

# Mobile promo calendar (source: the owner's promotions list, updated 1/1/27: device deals run through 1/14/27).
# Row: (name, start, end, savings, new line, upgrade, port, trade-in, DPP, plans)
# Re-run build_board.py any day: the card shows what is live, starting soon, or ending soon.
Y='✓'; N='✗'
BF_START=dt.date(2026,11,11); BF_END=dt.date(2027,1,14)
PP='Plus, Premium'
TIPS=[  # trade-in + 36-mo DPP required, no port needed
 ('Google — new lines', BF_START, BF_END, 'Up to $1,500', Y,N,N,Y,Y,PP),
 ('Google — upgrade', BF_START, BF_END, 'Up to $1,230', N,Y,N,Y,Y,PP),
 ('Samsung — new lines', BF_START, BF_END, 'Up to $1,300', Y,N,N,Y,Y,PP),
 ('Samsung — upgrade', BF_START, BF_END, 'Up to $1,100', N,Y,N,Y,Y,PP),
 ('Apple &amp; Moto — new lines', BF_START, BF_END, 'Up to $1,200', Y,N,N,Y,Y,PP),
 ('Apple &amp; Moto — upgrade', BF_START, BF_END, 'Up to $930', N,Y,N,Y,Y,PP),
 ('TIPs Plus Up — $200 on top of trade-in value', dt.date(2026,11,17), BF_END, 'Trade-in value + $200', Y,N,N,Y,Y,'All XM plans'),
]
NOTRADE=[  # DPP required, no trade-in
 ('moto g play 2026 “On Us”', dt.date(2026,11,17), BF_END, '$220', Y,N,Y,N,Y,'All XM plans'),
 ('Google — new lines', BF_START, BF_END, '$750', Y,N,Y,N,Y,PP),
 ('Google — upgrade', BF_START, BF_END, '$550', N,Y,N,N,Y,PP),
 ('Samsung — new lines', dt.date(2026,8,26), BF_END, '$500', Y,N,Y,N,Y,PP),
 ('Samsung — upgrade', dt.date(2026,10,9), BF_END, '$300', N,Y,N,N,Y,PP),
 ('Apple &amp; Moto — new lines', BF_START, BF_END, '$400', Y,N,Y,N,Y,PP),
 ('Apple &amp; Moto — upgrade', BF_START, BF_END, '$200', N,Y,N,N,Y,PP),
]
ANYTIME=[  # existing lines only, no trade-in, no port
 ('Apple iPhones', BF_START, BF_END, '$200', N,Y,N,N,Y,PP),
 ('Google', BF_START, BF_END, '$300', N,Y,N,N,Y,PP),
 ('Samsung (XM only)', dt.date(2026,10,9), BF_END, '$300', N,Y,N,N,Y,PP),
]
WATCH=[
 ('Diamond members — $300 off watches (redeem code before purchase, in the XM buy flow)', dt.date(2026,5,11), BF_END, '$299.99', Y,N,N,N,Y,'Smartwatch Data Plan'),
]
SERVICE=[  # (name, start, end, details)
 ('Free XM line — first Mobile Select line $0 x 12 mo (or Mobile Plus $15 x 12 mo)', None, None, 'Always on · new to XM · 1 new line · 300 Mbps+ internet (new or existing) · no port or DPP needed · stacks with device deals'),
 ('Waived $25 line activation fee', dt.date(2026,5,11), BF_END, 'New XM customers only · every mobile, watch and tablet line on their first order · new line activation · all XM data plans'),
]
def _timing(s,e):
    if s is None: return 'Ongoing'
    t=f'{s.month}/{s.day}'+(f'/{s.year-2000}' if s.year!=2026 else '')
    t+='–'+f'{e.month}/{e.day}'+(f'/{e.year-2000}' if e.year!=2026 else '')
    return t
def _status(s,e,pub):
    if s is None: return ''
    if (s-pub).days==1: return f' <b style="color:#b45309;background:#fef3c7;padding:1px 5px;border-radius:4px">🔔 STARTS TOMORROW {s.month}/{s.day}</b>'
    if pub<s: return f' <span class="mut">(starts {s.month}/{s.day})</span>'
    if 0<=(e-pub).days<=3: return f' <span class="mut">(ends {e.month}/{e.day})</span>'
    return ''
def bf_table(rows,pub,cols=('Deal','Timing','Savings','New line','Upgrade','Port','Trade-in','DPP','Plans')):
    trs=''.join(f'<tr><td class="nm">{n}</td><td>{_timing(s,e)}{_status(s,e,pub)}</td><td><b>{sv}</b></td><td>{nw}</td><td>{up}</td><td>{po}</td><td>{tr}</td><td>{dp}</td><td style="text-align:left">{pl}</td></tr>' for n,s,e,sv,nw,up,po,tr,dp,pl in rows)
    return '<table class="nowrap"><thead><tr>'+''.join(f'<th>{c}</th>' for c in cols)+f'</tr></thead><tbody>{trs}</tbody></table>'
def svc_table(rows,pub):
    trs=''.join(f'<tr><td class="nm" style="white-space:normal">{n}</td><td>{_timing(s,e)}{_status(s,e,pub)}</td><td style="text-align:left;white-space:normal">{d}</td></tr>' for n,s,e,d in rows)
    return f'<table><thead><tr><th>Deal</th><th>Timing</th><th>Details</th></tr></thead><tbody>{trs}</tbody></table>'
ML_START=dt.date(2026,12,3); ML_END=dt.date(2027,3,31)
def _live(s,e,pub):
    return ' <b style="color:#fff;background:#1E7E34;padding:1px 6px;border-radius:4px">LIVE</b>' if s<=pub<=e else _status(s,e,pub)
HUB='https://celestial.cable.comcast.com/knowledge/article-info?query=HOW20390'
FLF='https://celestial.cable.comcast.com/knowledge/article-info?query=DEALS122'
RV_START=dt.date(2026,11,17); RV_END=dt.date(2027,1,14)
RV_LINK='https://celestial.cable.comcast.com/knowledge/article-info?query=CD925'
def retail_visa_card(pub):
    """Retail-only $200 Visa promo (owner's request 12/11/26). Shown full-width at the top of Operations until it ends."""
    if pub>RV_END: return ''
    rows=[('Timing','November 17 – January 14'),('Mobile service','XM'),('Total savings','<b>$200 Virtual Visa Prepaid card</b> (per account)'),
      ('Who','New and existing members'),('Plans','All mobile plans <b>except By-the-Gig</b>'),
      ('Lines','Add <b>two new lines in-store, same day</b>. <b>Line 1:</b> must be a Mobile line with a <b>36-month DPP</b>. <b>Line 2:</b> Mobile, smartwatch or tablet (BYOD, PIF or DPP).'),
      ('Port required','No'),('New device required','<b>Yes</b> — one new mobile line must have a 36-month device DPP. Other lines can be DPP, BYOD or pay in full (PIF).')]
    trs=''.join(f'<tr><td class="nm" style="white-space:nowrap;vertical-align:top">{a}</td><td style="text-align:left">{b}</td></tr>' for a,b in rows)
    return ('<div class="card hl" style="grid-column:1/-1;border-color:#1E7E34;background:#EAF6EC"><h3 style="color:#1E7E34">💳 NEW · Retail only — $200 Visa Prepaid gift card when adding 2+ lines'
      f'{_live(RV_START,RV_END,pub)}</h3>'
      f'<div style="font-size:15px;margin-bottom:6px"><b>Add 2 lines in-store, same day → customer gets a $200 virtual Visa.</b> <a href="{RV_LINK}">Deal details (CD925) →</a></div>'
      f'<div class="tw"><table><tbody>{trs}</tbody></table></div>'
      '<div style="margin-top:6px"><b>Remember:</b> add both lines in-store on the same day · activate both lines within 30 days · $200 Visa per account · 75-day fulfillment · members who redeemed a Mastercard offer in 2026 are still eligible · virtual card valid up to 6 months, unused funds expire at expiration.</div></div>')
def multiline_card(pub):
    tbl=('<div class="tw"><table><thead><tr><th>Targeted deal</th><th>Discount</th><th>Lines needed</th><th>Shows in the member\'s marketing as</th></tr></thead><tbody>'
         '<tr><td class="nm">$30 multi-line</td><td><b>$30 off</b> monthly mobile service</td><td><b>3+</b> mobile lines</td><td style="text-align:left">“Buy two mobile lines, get one free”</td></tr>'
         '<tr><td class="nm">$60 multi-line</td><td><b>$60 off</b> monthly mobile service</td><td><b>4+</b> mobile lines</td><td style="text-align:left">“Buy two mobile lines, get two free”</td></tr></tbody></table></div>')
    steps=('<ol style="margin:6px 0 0;padding-left:20px">'
      f'<li><b>Check Einstein360 or the Membership Hub first</b> to see if the benefit is there (<a href="{HUB}">how to check</a>).</li>'
      '<li><b>Only position the $30 or $60 deal shown for that member</b> — never the other one.</li>'
      '<li><b>Redeem the member\'s benefit</b> and use their one-time coupon code at checkout.</li>'
      '<li><b>Add ALL required lines in their first XM order.</b></li>'
      f'<li><b>No multi-line discount, or can\'t meet the line count?</b> Position <a href="{FLF}"><b>First Line Free</b></a> if they qualify.</li></ol>')
    who=('<div style="margin-top:8px"><b>Who qualifies:</b> targeted members with the benefit in their membership hub · <b>new to Xfinity Mobile</b> · <b>Xfinity Internet at 300 Mbps or higher</b> · all required lines added in the <b>first</b> XM order · coupon code used at checkout.</div>'
         '<div style="margin-top:4px"><b>The lines:</b> Mobile Select or Mobile Plus · the $30 discount applies to the <b>3rd</b> line, the $60 to the <b>3rd and 4th</b> · existing Xfinity Internet 300 Mbps+ (Next Gen or legacy) · no new DPP device, port or 36-month DPP needed · smartwatch and tablet lines don\'t count.</div>'
         '<div style="margin-top:4px"><b>Stacking:</b> <b>can stack with XM device deals</b> (TIPs, flagship) · <b>not eligible to stack with the Free Line deal</b>.</div>'
         '<div style="margin-top:4px"><b>How long:</b> the discount continues as long as the member keeps the deal requirements. <span class="mut">Rewards members who bring multiple lines to Xfinity Mobile.</span></div>')
    return ('<div class="card hl" style="grid-column:1/-1"><h3>🎯 Targeted Multi-Line Discount — '
            f'{_timing(ML_START,ML_END)}{_live(ML_START,ML_END,pub)}</h3>{tbl}{steps}{who}</div>')
def bf_card(pub):
    allrows=[(c,*r) for c,rows in (('TIPs',TIPS),('No trade-in',NOTRADE),('Upgrade anytime',ANYTIME),('Watch',WATCH)) for r in rows]
    tmw=[(c,n,sv) for c,n,s,e,sv,*_ in allrows if s is not None and (s-pub).days==1]
    bullets=''
    if tmw:
        d=pub+dt.timedelta(days=1)
        bullets+=f'<li style="background:#fef3c7;border-left:4px solid #f59e0b;padding:4px 8px;border-radius:4px;list-style:none;margin-left:-18px"><b>🔔 STARTS TOMORROW ({d.month}/{d.day}) — {len(tmw)} deals:</b> '+' · '.join(f'{c}: {n} {sv}' for c,n,sv in tmw)+'</li>'
    bullets+=(
     '<li><b>TIPs (trade-in + DPP):</b> new lines up to <b>$1,500 Google · $1,300 Samsung · $1,200 Apple &amp; Moto</b> · upgrades up to $1,230 / $1,100 / $930 · Mobile Plus or Premium Unlimited</li>'
     '<li><b>TIPs Plus Up (from 11/17):</b> their trade-in value <b>+ $200</b> on new lines · all XM plans</li>'
     '<li><b>No trade-in:</b> new lines (port required) <b>$750 Google · $500 Samsung · $400 Apple &amp; Moto</b> · <b>moto g play 2026 “On Us”</b> ($220) · upgrades $550 / $300 / $200</li>'
     '<li><b>Upgrade anytime</b> (existing lines): $200 Apple iPhones · $300 Google · $300 Samsung</li>'
     '<li><b>Free line:</b> first Mobile Select line free for 12 months (always on, 300 Mbps+ internet) — <b>stacks with device deals</b>, not with the targeted multi-line discount</li>'
     '<li><b>Also:</b> Diamond members $300 off watches · waived $25 activation for new XM customers · most deals end '+f'{BF_END.month}/{BF_END.day}</li>')
    details=(
        '<details><summary>Show deal tables &amp; links</summary>'
        f'<div class="tw"><b><a href="{L}#TIPSdeals">TIPs — trade-in required</a></b>{bf_table(TIPS,pub)}</div>'
        f'<div class="tw" style="margin-top:6px"><b><a href="{L}#notradein">No trade-in</a></b>{bf_table(NOTRADE,pub)}</div>'
        f'<div class="tw" style="margin-top:6px"><b><a href="{L}#anytime">Upgrade anytime</a> (existing lines only)</b>{bf_table(ANYTIME,pub)}</div>'
        f'<div class="tw" style="margin-top:6px"><b>Smartwatch</b>{bf_table(WATCH,pub)}</div>'
        f'<div class="tw" style="margin-top:6px"><b>Free line &amp; service discounts</b>{svc_table(SERVICE,pub)}</div>'
        '</details>')
    return f'<div class="card" style="grid-column:1/-1"><h3>📱 Mobile deals — live now, most through {BF_END.month}/{BF_END.day}</h3><ul>{bullets}</ul>{details}</div>'
# Cleaning tiers revolve with month-to-date RGUs (ties: XM+ units, then ACC). Tasks stay with the tier.
CLEAN_TASKS=[
    ('Top',['Organize equipment','Safe','BAPIs']),
    ('Middle',['Trash','Table tops','Supply rack & ordering']),
    ('Bottom',['Vacuum sales floor (openers)','Mop back room','Bathrooms']),
]
SHORT={'Joshua':'Josh','Joseph':'Joe'}
def clean_tiers(state):
    ranked=sorted(state['reps'],key=lambda r:(-r['rgu'],-r['plus'],-r['acc'],r['name']))
    names=[SHORT.get(r['name'].split()[0],r['name'].split()[0]) for r in ranked]
    base,extra=divmod(len(names),3); out=[]; i=0
    for k,(t,tasks) in enumerate(CLEAN_TASKS):
        size=base+(1 if k>=3-extra else 0)  # leftovers go to the lower tiers
        out.append({'name':t,'reps':names[i:i+size],'tasks':tasks}); i+=size
    return out
def clean_html(state):
    rows=''.join(f'<tr><td class="nm"><b>{t["name"]}</b></td><td style="text-align:left">{", ".join(t["reps"])}<br><span class="mut">{" · ".join(t["tasks"]).replace("&","&amp;")}</span></td></tr>' for t in clean_tiers(state))
    return (f'<div class="card"><h3>🧹 Cleaning — every day</h3><table><tbody>{rows}</tbody></table>'
      '<div class="mut" style="margin-top:4px">Tiers rotate daily with month-to-date RGUs.</div>'
      '<div style="margin-top:6px"><a href="https://claude.ai/artifact/23YtGSRELbJUPeHgzEnQ9F"><b>Log your cleaning →</b></a></div></div>')
def no_usage_html():
    """Weekly No Usage report, pasted by the owner into no_usage.json. No file = no card."""
    f=Path(__file__).with_name('no_usage.json')
    if not f.exists(): return ''
    u=json.loads(f.read_text()); added=dt.date.fromisoformat(u['added'])
    rows=''.join(f'<tr><td class="nm">{n}</td><td{" class=\"bad\"" if v>u["store"] else ""}>{v}%</td></tr>' for n,v in sorted(u['reps'].items(),key=lambda x:(-x[1],x[0])))
    return (f'<div class="card"><h3>📵 No Usage — weekly report</h3><b>Store {u["store"]}% · goal under 10%</b> <span class="mut">(report added {added.month}/{added.day})</span>'
      f'<div class="tw" style="margin-top:6px"><table><thead><tr><th>Name</th><th>No usage</th></tr></thead><tbody>{rows}</tbody></table></div>'
      '<div class="mut" style="margin-top:4px">Lower is better. Red = above the store number.</div></div>')
def recap_html(state,d,rank,nmk,nps):
    """Last-day-of-month recap: store close-out + per-rep wins and focus areas for next month.
    Uses only the month-to-date numbers already in state.json."""
    S=state['store']; TGT=state['target']; ACT=S['rgu']; GOAL=math.ceil(TGT*1.25)
    nxt=(d.replace(day=28)+dt.timedelta(days=4)).strftime('%B')
    reps=[r for r in state['reps'] if r['rgu']>0]
    first=lambda r:r['name'].split()[0]
    att=lambda r:(r['plus']/r['mo']*100 if r['mo'] else None)
    tab=lambda r:r['mt']-r['mo']
    # store leaders (ties share the title)
    def lead(key):
        vals=[key(r) for r in reps if key(r) is not None]
        top=max(vals) if vals else None
        return {r['name'] for r in reps if top and key(r)==top}
    L_RGU,L_INT,L_TV,L_TAB,L_ATT,L_ACC,L_W=(lead(k) for k in (lambda r:r['rgu'],lambda r:r['int'],lambda r:r['tv'],tab,lambda r:att(r) if r['mo']>=10 else None,lambda r:r['acc'],lambda r:r['wear']))
    cards=''
    for r in sorted(reps,key=lambda r:-r['rgu']):
        a=att(r); w=[]; f=[]
        if r['name'] in L_RGU: w.append(f"<b>{'Tied #1' if len(L_RGU)>1 else 'Store #1'} in RGUs</b> — {r['rgu']}")
        elif r['rgu']>=75: w.append(f"<b>{r['rgu']} RGUs</b> — cleared the 75 target")
        elif r['rgu']>=60: w.append(f"<b>{r['rgu']} RGUs</b> — over the 60 minimum")
        if a is not None and r['mo']>=10 and r['name'] in L_ATT: w.append(f"<b>Store-best XM+ attach</b> — {a:.0f}% ({r['plus']} of {r['mo']})")
        elif a is not None and a>=65: w.append(f"XM+ attach {a:.0f}% ({r['plus']} of {r['mo']})")
        for s,lab,val in ((L_INT,'internet',r['int']),(L_TAB,'tablets',tab(r)),(L_TV,'TV',r['tv']),(L_ACC,'accessories',f"${r['acc']:,.0f}"),(L_W,'watches',r['wear'])):
            if r['name'] in s: w.append(f"{'Tied #1' if len(s)>1 else 'Store #1'} in {lab} — {val}")
        if r['tv']>=4 and r['name'] not in L_TV: w.append(f"{r['tv']} TVs — hit the 4 minimum")
        if tab(r)>=8 and r['name'] not in L_TAB: w.append(f"{tab(r)} tablets — hit the 8 minimum")
        if r['acc']>=450 and r['name'] not in L_ACC: w.append(f"${r['acc']:,.0f} accessories — over $450")
        if not w: w.append(f"{r['rgu']} RGUs on the board this month")
        if r['rgu']<60: f.append(f"<b>Get to 60+ RGUs</b> (closed at {r['rgu']}) — about 2 a day")
        if a is not None and a<65: f.append(f"<b>XM+ attach to 65%</b> (was {a:.0f}%) — Plus first on every line")
        if STD['jan'] and r['mo']<45: f.append(f"<b>XM: 45 (3 a day)</b> (had {r['mo']}) — mobile-only on every walk-in")
        if tab(r)<8: f.append(f"<b>Tablets: 8+</b> (had {tab(r)}) — pitch the $90 Internet + tablet bundle")
        if r['tv']<STD['tv']: f.append(f"<b>TV: {STD['tv']}+{' (2 a week)' if STD['jan'] else ''}</b> (had {r['tv']}) — ask for TV on every Internet sale")
        if r['wear']<4: f.append(f"<b>Watches: 4+</b> (had {r['wear']})")
        if r['acc']<STD['acc']: f.append(f"<b>Accessories: ${STD['acc']:,}+</b> (had ${r['acc']:,.0f})")
        if not f: f.append(f"Keep the standard — aim for 75+ RGUs again")
        cards+=(f'<div class="card"><h3>{r["name"]} · {r["rgu"]} RGUs</h3>'
                f'<div style="color:var(--g);font-weight:700;font-size:12px;text-transform:uppercase">🏆 Wins</div><ul>'+''.join(f'<li>{x}</li>' for x in w[:3])+'</ul>'
                f'<div style="border:2px solid var(--p);background:var(--pl);border-radius:10px;padding:8px 10px;margin-top:10px"><div style="color:var(--p);font-weight:800;font-size:13px;text-transform:uppercase;letter-spacing:.3px">🎯 {nxt} focus</div><ul style="margin-top:4px">'+''.join(f'<li>{x}</li>' for x in f[:3 if STD['jan'] else 2])+'</ul></div></div>')
    STAB=S['mt']-S['mo']; ATT=S['plus']/S['mo']*100 if S['mo'] else 0
    store=(f'<div class="tiles">'
      f'<div class="tile"><div class="l">Final RGUs</div><div class="v">{ACT}</div><div class="x">{ACT/TGT*100:.1f}% of {TGT} plan</div></div>'
      f'<div class="tile"><div class="l">125% line</div><div class="v{" red" if ACT<GOAL else ""}">{GOAL}</div><div class="x">{("closed "+str(GOAL-ACT)+" short") if ACT<GOAL else "made it"}</div></div>'
      f'<div class="tile"><div class="l">Market rank</div><div class="v">#{rank}</div><div class="x">of {nmk} stores</div></div>'
      f'<div class="tile"><div class="l">XM+ attach</div><div class="v{" red" if ATT<65 else ""}">{ATT:.0f}%</div><div class="x">goal 65%</div></div></div>'
      f'<div class="card green" style="margin-bottom:10px"><h3>🏆 {d.strftime("%B")} as a store</h3><ul>'
      f'<li><b>{ACT} RGUs</b> · {S["int"]} Internet · {S["tv"]} TV · {STAB} tablets · {S["wear"]} watches · ${S["acc"]:,.2f} accessories</li>'
      f'<li><b>NPS {nps:.1f}</b>'+(f' on {state["nps"]["59010"][0]} responses' if state["nps"]["59010"][0] is not None else '')+'</li></ul></div>')
    return (f'<section class="sec" id="recap"><div class="band"><span class="n">★</span><div><b>{d.strftime("%B")} Recap</b><span class="sub">Month closed — wins and what each of us takes into {nxt}</span></div></div>'
      f'{store}<div class="grid">{cards}</div>'
      f'<div class="mut" style="margin-top:6px">'+('January standards: '+JAN_LINE+' · 60 RGUs minimum.' if STD['jan'] else 'Standards: 60 RGUs minimum (75 target) · 65% XM+ attach · 4 TVs · 8 tablets · 4 watches · $450 accessories.')+'</div></section>')
import os
JAN_START=dt.date(2027,1,1)
def std(pub):
    """Rep standards by publish date. January 2027 on: owner's new monthly focus (set 12/31/2026)."""
    if pub>=JAN_START: return dict(jan=True,nps=86,xm=45,tv=8,tab=8,wear=4,acc=900)
    return dict(jan=False,nps=90,xm=None,tv=4,tab=8,wear=4,acc=450)
STD=std(dt.date(2026,12,1))
JAN_LINE='45 XM (3 a day) · 8 TVs (2 a week) · 65% XM+ · 8 tablets (2 a week) · 4 watches (1 a week) · $900 ACC · 86% NPS'
RECAP_FILE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'last_recap.json')
def recap_block(state,d,LEFT,rank,nmk,nps):
    """Month-end recap. Open on its first build (last day of the month); every build after that —
    for the rest of the following month — keeps it as a collapsed 'tap to open' reference."""
    key=d.strftime('%Y-%m'); saved=None
    try: saved=json.load(open(RECAP_FILE))
    except Exception: pass
    first=False
    if LEFT==0:
        full=recap_html(state,d,rank,nmk,nps)
        first=not(saved and saved.get('key')==key)
        saved=dict(key=key,month=d.strftime('%B'),nxt=(d.replace(day=28)+dt.timedelta(days=4)).strftime('%B'),html=full)
        json.dump(saved,open(RECAP_FILE,'w'))
    if not saved: return ''
    if first: return saved['html']
    inner=saved['html'].replace('<section class="sec" id="recap">','<div>',1)
    inner=inner[:inner.rindex('</section>')]+'</div>'
    return (f'<section class="sec" id="recap" style="margin-top:10px"><div class="card"><details><summary>★ {saved["month"]} recap &amp; {saved["nxt"]} focus items — tap to open</summary>'
            f'{inner}</details></div></section>')
def build(state,pub,out):
    global STD
    STD=std(pub)
    S=state['store']; d=dt.date.fromisoformat(state['date'])
    DAY=d.day; DIM=calendar.monthrange(d.year,d.month)[1]; LEFT=DIM-DAY; L=max(LEFT,1); LEFT_TXT=(f'{LEFT} days left' if LEFT else 'final day — month closed'); TGT=state['target']; GOAL=math.ceil(TGT*1.25); ACT=S['rgu']; GAP=GOAL-ACT; PACE=ACT/DAY; SELL=35
    DATE_LONG=d.strftime('%B ')+str(d.day)+', 2026'; DATE_MD=f'{d.month}/{d.day}'
    PLAN_HIST=' → '.join(str(x) for x in state['plan_history'])
    reps=state['reps']; n=len(reps)
    _tr=state['market']['59010'].get('trend'); TF=(_tr/100*TGT/ACT) if (_tr and ACT>0) else DIM/DAY  # report's own trend multiplier (Store-MTD RGU Trend / Activated)
    R=[(r['name'],r['rgu'],r['rgu']*TF/60*100,r['int'],r['tv'],r['voice'],r['home'],r['mt'],r['mo'],r['sel'],r['plus'],r['leg'],r['wear'],r['acc'],0) for r in reps]
    SHARE=math.ceil((ACT+SELL*LEFT)/n)
    m=lambda x:f"${x:,.2f}"
    nps=state['nps']['59010'][1]
    MO=S['mo']; PL=S['plus']; Mtot=MO/DAY*LEFT; Ptot=0.65*(MO+Mtot); RATE=((Ptot-PL)/Mtot*100 if Mtot else 65.0)
    ATT0=PL/MO*100; STAB=S['mt']-S['mo']
    TVN=max(0,STD['tv']*n-S['tv']); TABN=max(0,STD['tab']*n-STAB); WN=max(0,STD['wear']*n-S['wear'])
    def fl(b): return ' class="bad"' if b else ''
    slim=""
    for nme,g,t,i,tv,v,h,mt,mo,se,pl,lg,w,acc,cm in R:
        att=pl/mo*100 if mo else 0
        slim+=f'<tr><td class="nm">{nme}</td><td>{g}</td><td>{g/75*100:.0f}%</td><td{fl(tv<=0)}>{tv}</td><td>{mt-mo}</td><td{fl(att<65)}>{att:.0f}%</td><td{fl(acc==0)}>${acc:,.0f}</td></tr>'
    full=""
    for nme,g,t,i,tv,v,h,mt,mo,se,pl,lg,w,acc,cm in R:
        att=pl/mo*100 if mo else 0
        full+=f'<tr><td class="nm">{nme}</td><td>{g}</td><td>{t:.1f}%</td><td>{i}</td><td>{tv}</td><td>{mt}</td><td>{mt-mo}</td><td>{pl}</td><td{fl(att<65)}>{att:.2f}%</td><td>${pl*40:,}</td><td>{m(acc)}</td></tr>'
    full+=f'<tr class="tot"><td class="nm">STORE</td><td>{ACT}</td><td>{(state['market']['59010'].get('trend') or ACT/(TGT*DAY/DIM)*100):.1f}%</td><td>{S["int"]}</td><td>{S["tv"]}</td><td>{S["mt"]}</td><td>{STAB}</td><td>{PL}</td><td>{ATT0:.2f}%</td><td>${PL*40:,}</td><td>{m(S["acc"])}</td></tr>'
    mk_rows=[]
    for c,s in state['market'].items():
        mk_rows.append(dict(c=c,name=s['name'],tg=s['target'],a=s['rgu'],t=s.get('trend') or s['rgu']/(s['target']*DAY/DIM)*100,conv=s['rgu']/s['traffic']*100,tv=s['tv'],tab=s['mt']-s['mo'],w=s['wear'],at=s['plus']/s['mo']*100 if s['mo'] else 0,acc=s['acc'],nps=(state['nps'].get(c) or [0,None])[1]))
    mk_rows.sort(key=lambda x:-x['t'])
    mk=""
    for k,x in enumerate(mk_rows,1):
        me=x['c']=='59010'; nm=x['name']+(' (us)' if me else '')
        npsc='' if x['nps'] is None else f"{x['nps']:.1f}"
        mk+=f'<tr{" class=\"me\"" if me else ""}><td>{k}</td><td class="nm">{nm}</td><td>{x["a"]}/{x["tg"]}</td><td>{x["t"]:.1f}%</td><td>{x["conv"]:.1f}%</td><td>{x["tv"]}</td><td>{x["tab"]}</td><td>{x["w"]}</td><td{fl(x["at"]<65)}>{x["at"]:.0f}%</td><td>{m(x["acc"])}</td><td>{npsc}</td></tr>'
    rank=[x['c'] for x in mk_rows].index('59010')+1
    gp=""
    XMC=(lambda mo:f'<td>{max(0,STD["xm"]-mo)}</td>') if STD['jan'] else (lambda mo:'')
    for nme,g,t,i,tv,v,h,mt,mo,se,pl,lg,w,acc,cm in R:
        tab=mt-mo; need=(SHARE-g)/L; pace=g/DAY
        gp+=f'<tr><td class="nm">{nme}</td><td{fl(need>pace)}>{need:.1f} <span class="mut">(now {pace:.1f})</span></td>{XMC(mo)}<td>{max(0,STD['tv']-tv)}</td><td>{max(0,STD['tab']-tab)}</td><td>{max(0,STD['wear']-w)}</td><td>${max(0,STD['acc']-acc):,.0f}</td></tr>'
    cp=""
    for lab,dd in [(("Sun " if dt.date(d.year,d.month,x).weekday()==6 else ("Sat " if x==DIM else "Mon "))+f"{d.month}/{x}",x) for x in sorted({x for x in range(1,DIM+1) if dt.date(d.year,d.month,x).weekday()==6}|{DIM})]:
        if dd<=DAY: continue
        f=(dd-DAY)/L; mo_=MO+Mtot*f; pl_=PL+(Ptot-PL)*f; rg=ACT+round(SELL*LEFT*f)
        cp+=f'<tr><td class="nm">{lab}</td><td>{rg} <span class="mut">({rg/GOAL*100:.0f}% of {GOAL})</span></td><td>{pl_/mo_*100:.0f}%</td><td>{S["tv"]+round(TVN*f)}</td><td>{STAB+round(TABN*f)}</td><td>{S["wear"]+round(WN*f)}</td></tr>'
    ystore=state.get('daily_store_rgu',0)
    mv=sorted([(r['daily'],r['name'].split()[0]) for r in reps if r.get('daily',0)>0],reverse=True)
    wins=[f'<li><b>Store {ystore:+d} RGUs yesterday</b>'+(' (chargebacks/deactivations)' if ystore<0 else '')+f' ({ACT-ystore} → {ACT})</li>']
    if mv: wins.append('<li><b>'+mv[0][1]+f' +{mv[0][0]}</b>'+''.join(f' · {nm_} +{v}' for v,nm_ in mv[1:3])+'</li>')
    tv4=[r['name'].split()[0] for r in reps if r['tv']>=4]
    wins.append('<li>TV minimum (4) hit: '+', '.join(tv4)+'</li>' if tv4 else f"<li>Tablets: Sunrise has {STAB}</li>")
    lead=[k for k,v in (('tablets',max(mk_rows,key=lambda x:x['tab'])['c']=='59010'),('accessories',max(mk_rows,key=lambda x:x['acc'])['c']=='59010'),('watches',max(mk_rows,key=lambda x:x['w'])['c']=='59010')) if v]
    if lead: wins.append('<li>Sunrise leads the market in '+', '.join(lead)+'</li>')
    flat=[r['name'].split()[0] for r in reps if r.get('daily',1)==0]
    above=[r['name'].split()[0] for r in reps if r['mo'] and r['plus']/r['mo']>=.65]
    tv0=[r['name'].split()[0] for r in reps if r['tv']==0]
    foc=[f'<li><b>NPS {nps:.1f}</b> — '+('under' if nps<STD['nps'] else 'at')+f' our {STD["nps"]} goal'+(f' ({state["nps"]["59010"][0]} responses)' if state["nps"]["59010"][0] is not None else '')+'</li>',
         f'<li><b>XM+ Attach {ATT0:.0f}%</b> — goal 65%'+(' · above 65%: '+', '.join(above) if above else '')+'</li>']
    behind=[f"{r['name'].split()[0]} ({r['rgu']})" for r in reps if r['rgu']*TF<60]
    foc.insert(0,'<li><b>California ask: 60 RGUs this month is the minimum</b> to stay on the team (60 is the floor, not max pay)'+(' · behind the 60 pace: '+', '.join(behind) if behind else ' · everyone is on pace')+'</li>')
    if STD['jan']: foc.insert(0,'<li><b>JANUARY FOCUS — all systems good:</b> '+JAN_LINE+'</li>')
    foc.append('<li><b>PLAY CALL — MULTI-LINE:</b> every Internet customer new to Xfinity Mobile: check the <b>Membership Hub / Einstein360</b> for a targeted <b>$30 (3+ lines) or $60 (4+ lines)</b> discount — “buy two lines, get one or two free!” Position only the deal shown, put <b>all lines in the first order</b> with their coupon code. No discount → <b>First Line Free</b>.</li>')
    extra=[]
    if flat: extra.append('flat yesterday: '+', '.join(flat))
    if tv0: extra.append('0 TVs: '+', '.join(tv0))
    pr=state.get('prev_rank')
    if pr and pr!=rank: extra.append(f'market rank {"up" if rank<pr else "down"} to #{rank}')
    if extra: foc.append('<li>'+' · '.join(extra)+'</li>')
    WINS=''.join(wins); FOCUS=''.join(foc)
    MKT_SENT=f'<div class="card" style="margin-top:10px"><b>Market: Sunrise is #{rank} of {len(mk_rows)}</b> on trend ({mk_rows[rank-1]["t"]:.1f}%).'+(f' Next up: {mk_rows[rank-2]["name"]} at {mk_rows[rank-2]["t"]:.1f}%.' if rank>1 else '')
    NPS_STYLE='' if nps>=STD['nps'] else ' style="color:var(--r)"'
    NPS_SCORE=nps
    NPS_TEXT='<b>'+(f'Still under our {STD["nps"]} goal.' if nps<STD['nps'] else 'At goal — keep it there.')+f'</b>'+(f' {state["nps"]["59010"][0]} responses this month.' if state["nps"]["59010"][0] is not None else '')+' <b>Ask every customer for the survey</b> and set the expectation of a 9–10 experience before they leave. <br><a href="nps/"><b>Open the NPS Focus page →</b></a>'
    CLEAN=clean_html(state)
    NOUSE=''  # No Usage card removed 12/11 (report was inaccurate)
    GAMEPLAN=(f'''<section class="sec" id="plan"><div class="band"><span class="n">4</span><div><b>Game Plan</b><span class="sub">What we do from here</span></div></div>
    <div class="goalbox"><b class="t">🎯 Goal: {GOAL} RGUs (125% of the {TGT} plan)</b> — 100% doesn't pay.<br>{(f"We need <b>{GAP} more, {GAP/L:.1f} a day net</b>." if LEFT else f"Month closed at <b>{ACT}, {GAP} short</b> of the 125% line.")} Chargebacks and refunds pull RGUs back out, so <b>sell 35 a day</b> ({SELL*7} a week) for about {SELL*LEFT+ACT-GOAL} RGUs of cushion. We're at {PACE:.1f} a day — that's <b>about {math.ceil((SELL-PACE)*7/11)} more RGUs per rep, per week.</b><div class="mut" style="margin-top:4px">The plan moves with traffic and chargebacks ({PLAN_HIST}), so this resets daily.</div></div>
    <div class="two"><div class="card"><h3>The play call — every interaction</h3><ul><li><b>Internet customer new to Mobile? Check the Hub for the multi-line deal:</b> $30 off (3+ lines) or $60 off (4+ lines) — “buy two lines, get one or two free!” Position only the one shown, <b>all lines in the first order</b>, use their coupon code. None shown → First Line Free.</li><li><b>Internet → ask for TV</b> (only {S['tv']/S['int']*100:.0f}% attach today)</li><li><b>Every mobile line → Plus first</b>, Select as the step-down</li><li><b>Every walk-in → Internet + tablet + XM</b></li><li><b>Every device → accessory + a watch</b> ($10 Smartwatch Data Plan)</li></ul></div>
    <div class="card"><h3>This week, as a store</h3><ul><li><b>{SELL*7} RGUs</b> (35 a day)</li><li><b>~{RATE:.0f}% XM+ Attach</b> on every mobile-only sale</li><li><b>{round(TVN/L*7)} TVs · {round(TABN/L*7)} tablets · {round(WN/L*7)} watches</b></li><li>{('Everyone this month: '+JAN_LINE) if STD['jan'] else 'Everyone: 75 RGUs · 4 TVs · 40 Plus · 65% attach · $450 ACC · 4 watches · 8 tablets · 90% NPS'}</li></ul></div></div>
    <div class="tw"><table><thead><tr><th>Rep — what you still need</th><th>RGUs per day to {SHARE}</th>{'<th>XM to 45</th>' if STD['jan'] else ''}<th>TVs to {STD['tv']}</th><th>Tablets to {STD['tab']}</th><th>Watches to {STD['wear']}</th><th>ACC to ${STD['acc']}</th></tr></thead><tbody>{gp}</tbody></table></div>
    <div class="mut" style="margin-top:4px">{SHARE} RGUs = each rep's equal share of selling 35 a day. Red = needing more than your current pace.</div>
    <details open><summary>Show store checkpoints</summary><div class="tw"><table class="nowrap"><thead><tr><th>By end of</th><th>RGUs @ 35/day</th><th>XM+ attach</th><th>TVs</th><th>Tablets</th><th>Watches</th></tr></thead><tbody><tr class="me"><td class="nm">Today (Day {DAY})</td><td>{ACT}</td><td>{ATT0:.0f}%</td><td>{S['tv']}</td><td>{STAB}</td><td>{S['wear']}</td></tr>{cp}</tbody></table></div><div class="mut" style="margin-top:4px">Only the RGU line moves with the plan; the rest are the fixed individual minimums spread evenly.</div></details>
    <details><summary>Show TV tiers (NFL/CFB)</summary><div class="tw"><table><thead><tr><th>Tier</th><th>$/mo</th><th>Key channels</th></tr></thead><tbody><tr><td class="nm">TV Core</td><td>$65</td><td>ABC, CBS, FOX, NBC</td></tr><tr><td class="nm">Sports &amp; News</td><td>$90</td><td>+ESPN/2, FS1/2, conf. networks (in-state), Peacock Premium</td></tr><tr><td class="nm">World Soccer Ticket</td><td>$95</td><td>+Deportes channels, X1 Box</td></tr><tr><td class="nm">TV Premium</td><td>$135</td><td>+NFL Network, ESPNU, ESPNEWS, conf. networks (out-of-state)</td></tr><tr><td class="nm">+ More Sports/Ent</td><td>$9.99</td><td>BTN (out-of-state), NFL RedZone</td></tr></tbody></table></div></details></section>''' if LEFT else '')
    RECAP=recap_block(state,d,LEFT,rank,len(mk_rows),nps)
    BF_CARD=retail_visa_card(pub)+multiline_card(pub)+bf_card(pub)
    html=f'''<!DOCTYPE html>
    <html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Daily Huddle Board — Bridge Xfinity #59010 — {DATE_LONG} (MTD {d.month}/1-{DATE_MD})</title>
    <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&family=Inter:wght@400;500;600;700;800&display=swap">
    <style>
    /* Look follows the Citrus Heights Daily Heist Log sheet: navy frame, sunset gradient rules, pastel tinted columns */
    :root{{--navy:#1b1438;--pu:#7a3cf2;--pk:#ff3d8b;--te:#14b8b0;--or:#f7a93b;--lav:#ece8f9;--p:#6a30d6;--pl:#f6f3fd;--bd:#d9d3ea;--g:#1E7E34;--r:#d4204f;--a:#B8720C;--t:#1b1438;--mut:#6b6488;--fd:"Poppins","Inter",system-ui,-apple-system,"Segoe UI",Arial,sans-serif;--fb:"Inter",system-ui,-apple-system,"Segoe UI",Arial,sans-serif;--c1:#fde3ee;--c2:#ece8f9;--c3:#def5f1;--c4:#fdeadb;--c5:#fff3cf}}
    *{{box-sizing:border-box}} body{{margin:0;font-family:var(--fb);color:var(--t);background:#fff;font-size:15px;line-height:1.4;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
    .wrap{{max-width:1040px;margin:10px auto;padding:14px 18px 26px;border:3px solid var(--navy);border-radius:22px}}
    header{{position:relative;display:flex;justify-content:space-between;align-items:center;padding-bottom:14px;gap:10px;flex-wrap:wrap}}
    header::after{{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;border-radius:3px;background:linear-gradient(90deg,var(--pu),var(--pk) 50%,var(--or))}}
    header .logo{{display:flex;align-items:center;gap:12px}} header .logo svg{{width:54px;height:54px;flex:none}}
    header h1{{margin:0;font:800 clamp(26px,4.4vw,38px)/1 var(--fd);letter-spacing:-.01em}} header h1 .c{{color:var(--pu)}} header h1 .h{{color:var(--pk)}}
    header .s{{font:700 11px/1.2 var(--fb);letter-spacing:.24em;text-transform:uppercase;color:var(--navy);margin-top:6px}} header .d{{text-align:right;font:700 15px/1.2 var(--fb);color:var(--navy)}} header .d small{{display:block;font-weight:500;color:var(--mut);font-size:12px;margin-top:2px}}
    .goalbar{{background:linear-gradient(90deg,var(--c1),var(--c5));border:2px solid var(--navy);border-radius:12px;padding:8px 12px;margin:14px 0 10px;text-align:center;font-weight:700;color:var(--navy)}}
    nav{{display:flex;gap:6px;margin:8px 0;position:sticky;top:0;background:#fff;padding:6px 0;z-index:5}}
    nav a{{flex:1;text-align:center;background:var(--lav);border:2px solid var(--navy);border-radius:999px;padding:7px 2px;color:var(--navy);font:700 12px/1.2 var(--fb);letter-spacing:.08em;text-transform:uppercase;text-decoration:none}}
    .sec{{margin-top:20px}}
    .band{{display:flex;align-items:center;gap:10px;margin-bottom:10px}}
    .band::after{{content:"";flex:1;min-width:24px;height:2px;background:linear-gradient(90deg,var(--pk),var(--te))}}
    .band .n{{background:var(--navy);color:#fff;width:26px;height:26px;border-radius:50%;font:800 13px/1 var(--fb);display:flex;align-items:center;justify-content:center;flex:none}}
    .band div{{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}}
    .band b{{font:800 14px/1.2 var(--fb);text-transform:uppercase;letter-spacing:.2em;color:var(--navy)}} .band span.sub{{display:inline;font-size:12px;color:var(--mut);font-weight:500}}
    .grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}}
    .card{{border:1.5px solid var(--bd);border-radius:12px;padding:10px 12px;background:#fff}}
    .card h3{{margin:0 0 6px;font:800 13px/1.2 var(--fb);color:var(--navy);text-transform:uppercase;letter-spacing:.16em}}
    .card.alert{{background:#FFEAF2;border-color:var(--pk)}} .card.alert h3{{color:var(--r)}}
    .grid>*,.two>*{{min-width:0}} .card.hl{{border:3px solid var(--navy);background:#fff}} .card.hl h3{{font-size:15px;background:var(--c1);margin:-10px -12px 8px;padding:8px 12px;border-radius:9px 9px 0 0;text-align:center}}
    .card.green{{background:#E4F7F3;border-color:var(--te)}} .card.green h3{{color:#0b7d77}}
    .card ul{{margin:0;padding-left:18px}} .card li{{margin:2px 0}}
    .tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:10px}}
    .tile{{background:var(--c2);border:2px solid var(--navy);border-radius:12px;padding:8px 10px;text-align:center}} .tile:nth-child(4n+1){{background:var(--c1)}} .tile:nth-child(4n+2){{background:var(--c2)}} .tile:nth-child(4n+3){{background:var(--c3)}} .tile:nth-child(4n+4){{background:var(--c4)}}
    .tile .l{{font:800 10px/1.2 var(--fb);letter-spacing:.18em;text-transform:uppercase;color:var(--navy)}} .tile .v{{font:800 28px/1.15 var(--fd);font-variant-numeric:tabular-nums}} .tile .x{{font-size:12px;color:var(--mut)}}
    .tile .v.red{{color:var(--r)}}
    table{{width:100%;border-collapse:collapse;font-size:14px}}
    th{{background:var(--c2);color:var(--navy);font:800 10.5px/1.1 var(--fb);letter-spacing:.14em;text-transform:uppercase;padding:8px 7px;text-align:right;border-bottom:2px solid var(--navy)}} th:nth-child(5n+2){{background:var(--c1)}} th:nth-child(5n+3){{background:var(--c2)}} th:nth-child(5n+4){{background:var(--c3)}} th:nth-child(5n+5){{background:var(--c4)}} th:nth-child(5n+1){{background:var(--c5)}} th:first-child,td.nm{{text-align:left}} th:first-child{{background:var(--lav)}}
    td{{padding:6px 7px;text-align:right;border-bottom:1px solid #b4aad2;border-left:1px solid #d9d2ee;font-variant-numeric:tabular-nums;background:#f6f3fd}} td:first-child{{border-left:0}} td.nm{{font-weight:700}}
    tr:nth-child(even) td{{background:#e7e1f6}} tbody tr:hover td{{background:#d6cbf3}} td.bad{{background:#FFE0EA!important;color:var(--r);font-weight:800}} tr.tot td{{background:#FFEBDB!important;color:var(--navy);font-weight:800;border-top:2px solid var(--navy)}} tr.me td{{background:#EFE9FD!important;font-weight:800}}
    .tw{{overflow-x:auto;border:1.5px solid var(--bd);border-radius:12px}}
    .mut{{color:var(--mut);font-size:.85em;font-weight:400}}
    details{{margin-top:8px}} details:not([open])>*:not(summary){{display:none!important}} summary{{cursor:pointer;color:var(--p);font-weight:700;font-size:13px;padding:6px 0;list-style:none}} summary::before{{content:"▸ "}} details[open] summary::before{{content:"▾ "}}
    .nps{{display:flex;gap:18px;align-items:center;border:1.5px solid var(--bd);border-radius:12px;padding:10px 14px;flex-wrap:wrap}}
    .nps .big{{font:800 44px/1 var(--fd);color:var(--pk);text-align:center}} .nps .big small{{display:block;font:700 10px/1.2 var(--fb);letter-spacing:.16em;text-transform:uppercase;color:var(--mut)}}
    .two{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:10px 0}}
    .nowrap td,.nowrap th{{white-space:nowrap}}
    a{{color:var(--p)}} .goalbox{{background:#E4F7F3;border:2px solid var(--navy);border-radius:12px;padding:10px 14px;margin-bottom:10px}}
    .goalbox b.t{{color:#0b7d77;text-transform:uppercase;letter-spacing:.06em}}
    .foot{{font:600 11px/1.3 var(--fb);letter-spacing:.06em;color:var(--mut);margin-top:16px;text-align:center}}
    @media(max-width:760px){{.wrap{{margin:0;padding:12px 10px 22px;border-width:2px;border-radius:14px}} .grid,.two{{grid-template-columns:1fr}} .tiles{{grid-template-columns:repeat(2,1fr)}} header h1{{font-size:26px}} header .d{{text-align:left}} table{{font-size:13px}} nav{{gap:4px}} nav a{{font-size:11px;letter-spacing:.02em;padding:7px 0;min-width:0}}}}
    @page{{size:11in 8.5in landscape;margin:.3in}}
    @media print{{body{{font-size:11px}} nav{{display:none}} .wrap{{max-width:none;margin:0;padding:8px;border-width:2px}} .sec{{break-after:page;margin-top:0}} .sec:last-of-type{{break-after:auto}} table{{font-size:10.5px}} .tile .v{{font-size:20px}} th{{font-size:9px}} td{{padding:3px 6px}} summary{{display:none}} details:not([open]){{display:none}} #ops{{break-after:auto}} #nps{{break-after:page}} .card{{break-inside:avoid}}}}
    </style></head><body><div class="wrap">
    <header><div class="logo"><svg viewBox="0 0 54 54" aria-hidden="true"><defs><linearGradient id="sn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff3d8b"/><stop offset="1" stop-color="#f7a93b"/></linearGradient></defs><circle cx="33" cy="26" r="15" fill="url(#sn)" opacity=".55"/><path d="M14 46 C14 34 16 24 20 14" stroke="#1b1438" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M20 14 C12 10 6 14 4 20 M20 14 C14 8 24 4 32 10 M20 14 C28 12 34 18 32 24 M20 14 C14 16 10 22 12 28" stroke="#1b1438" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M6 48 H48" stroke="#1b1438" stroke-width="3" stroke-linecap="round"/></svg><div><h1><span class="c">Citrus</span> <span class="h">Heights</span></h1><div class="s">Daily Huddle Board · Store #59010 — Sunrise Plaza</div></div></div><div class="d">{DATE_LONG} (MTD {d.month}/1-{DATE_MD})<small>Day {DAY} of {DIM} · {LEFT_TXT}</small></div></header>
    {(f'<div class="goalbar">🎯 GOAL: 125% OF PLAN = {GOAL} RGUs &nbsp;·&nbsp; we\'re at {ACT} &nbsp;·&nbsp; sell 35 a day to cover chargebacks &amp; refunds</div>' if LEFT else f'<div class="goalbar">📅 {d.strftime("%B").upper()} IS CLOSED: {ACT} RGUs &nbsp;·&nbsp; {ACT/TGT*100:.1f}% of plan &nbsp;·&nbsp; tap ★ Recap to review</div>')}
    <nav>{'<a href="#recap">★ Recap</a>' if RECAP else ''}<a href="#ops">① Operations</a><a href="#nps">② NPS</a><a href="#results">③ Results</a>{'<a href="#plan">④ Game Plan</a>' if LEFT else ''}</nav>
    {RECAP}

    <section class="sec" id="ops"><div class="band"><span class="n">1</span><div><b>Operations &amp; Updates</b><span class="sub">Start here</span></div></div>
    <div class="grid">
    {BF_CARD}
    <div class="card"><h3>🌐 Internet pricing &amp; CSG codes</h3><details><summary>Show pricing table</summary><div class="tw"><table class="nowrap"><thead><tr><th>Speed tier</th><th>300 Mbps</th><th>500 Mbps</th><th>1 Gig</th><th>1.2 Gig</th><th>2 Gig</th></tr></thead><tbody>
    <tr><td class="nm">WiFi gateway · Unlimited data · Free line deal</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td></tr>
    <tr><td class="nm">Peacock Premium</td><td>✗</td><td>✗</td><td>✓</td><td>✓</td><td>✓</td></tr>
    <tr><td class="nm">5-year deal ($ · CSG)</td><td>$45 · 2XC</td><td>$50 · 2XA</td><td>$60 · 2X6</td><td>$85 · 2X8</td><td>$85 · 2XB</td></tr>
    <tr><td class="nm">1-year deal ($ · CSG)</td><td>$40 · 2X7</td><td>$45 · 2X9</td><td>$50 · 2XE</td><td>$80 · 2X5</td><td>$80 · 2XD</td></tr>
    <tr><td class="nm">Everyday Price (EDP)</td><td>$70</td><td>$85</td><td>$100</td><td>$130</td><td>$130</td></tr></tbody></table></div></details></div>
    <div class="card green"><h3>⌚ New: Smartwatch Data Plan</h3><b>$10/mo · $0 activation · 5 GB talk &amp; text · its own phone number.</b> Works for new lines or BYOD, XMC eligible.<ul><li>Pitch it to <b>parents of young kids</b> and workout/errand customers</li><li>Apple &amp; Samsung only — <b>Google not eligible yet</b></li></ul>
    <details><summary>Show standalone vs. paired</summary><div class="tw"><table><thead><tr><th></th><th>Standalone (Data Plan)</th><th>Paired (Smartwatch fee)</th></tr></thead><tbody>
    <tr><td class="nm">Cost</td><td>$10/mo</td><td>$10/mo</td></tr><tr><td class="nm">Own number</td><td>Yes</td><td>No</td></tr><tr><td class="nm">Data</td><td>5 GB, then 5/2 Mbps</td><td>Uses phone's data</td></tr><tr><td class="nm">Watches</td><td>Apple, Samsung</td><td>Apple, Samsung, Google</td></tr><tr><td class="nm">Apple needs</td><td>iPhone 11+ · OS 26.1+</td><td>iPhone 6s+ · iOS 14+</td></tr></tbody></table></div><div class="mut" style="margin-top:4px">No international roaming or travel passes on watches ($0.30/MB pay-as-you-go on the paired line).</div></details></div>
    {CLEAN}
    {NOUSE}
    </div>
    <div class="mut" style="margin-top:8px">BMOR standards: inventory counts solid · overtime ≤2% · zero Disco/Reco · No Usage under 10%</div></section>

    <section class="sec" id="nps"><div class="band"><span class="n">2</span><div><b>NPS</b><span class="sub">How customers rate us</span></div></div>
    <div class="nps"><div class="big"{NPS_STYLE}>{NPS_SCORE:.1f}<small>MTD · goal {STD['nps']}</small></div>
    <div style="flex:1;min-width:240px">{NPS_TEXT}</div></div></section>

    <section class="sec" id="results"><div class="band"><span class="n">3</span><div><b>Results</b><span class="sub">Where we are after Day {DAY}</span></div></div>
    <div class="tiles">
    <div class="tile"><div class="l">RGUs MTD</div><div class="v">{ACT}</div><div class="x">{ACT/TGT*100:.1f}% of {TGT} plan</div></div>
    <div class="tile"><div class="l">Goal (125%)</div><div class="v red">{GAP}</div><div class="x">{(f"to go · {GAP/L:.1f}/day net" if LEFT else "short at month close")}</div></div>
    <div class="tile"><div class="l">Pace</div><div class="v">{PACE:.1f}/day</div><div class="x">need 35 · +{SELL-PACE:.1f} more</div></div>
    <div class="tile"><div class="l">XM+ Attach</div><div class="v{' red' if ATT0<65 else ''}">{ATT0:.0f}%</div><div class="x">goal 65% · {S['plus']} Plus units</div></div></div>
    <div class="two"><div class="card green"><h3>🏆 Wins</h3><ul>{WINS}</ul></div>
    <div class="card alert"><h3>👀 Focus</h3><ul>{FOCUS}</ul></div></div>
    <div class="tw"><table><thead><tr><th>Rep</th><th>RGUs</th><th>% of 75</th><th>TV</th><th>Tablets</th><th>XM+ Attach</th><th>ACC</th></tr></thead><tbody>{slim}</tbody></table></div>
    <div class="mut" style="margin-top:4px">Red = TV at 0, XM+ Attach under 65%, or $0 accessories.</div>
    <details open><summary>Show full rep detail (Internet, mobile, XM+ units, commissions)</summary><div class="tw"><table class="nowrap"><thead><tr><th>Rep</th><th>RGUs</th><th>Trend</th><th>Internet</th><th>TV</th><th>Mobile</th><th>Tablets</th><th>XM+ units</th><th>XM+ attach</th><th>XM+ earned</th><th>ACC</th></tr></thead><tbody>{full}</tbody></table></div></details>
    {MKT_SENT}
    <details open><summary>Show market table</summary><div class="tw"><table class="nowrap"><thead><tr><th>#</th><th>Store</th><th>RGUs / plan</th><th>Trend</th><th>Conv</th><th>TV</th><th>Tablets</th><th>Watches</th><th>XM+ attach</th><th>ACC</th><th>NPS</th></tr></thead><tbody>{mk}</tbody></table></div></details></div></section>

    {GAMEPLAN}
    <div class="foot">XM+ Attach = Plus ÷ Mobile Only · XM+ earned = Plus × $40 · Tablets = Mobile &amp; Tablet − Mobile Only</div>
    </div>
    </body></html>'''
    open(out,'w').write(html)
    print('div depth',len(re.findall(r'<div[\s>]',html))-len(re.findall(r'</div>',html)),len(html))

if __name__=='__main__':
    st=json.load(open(sys.argv[1])); pub=dt.date.fromisoformat(sys.argv[2]); build(st,pub,sys.argv[3])
