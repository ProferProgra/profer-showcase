#!/usr/bin/env python3
"""Generate public GitHub README catalogs only; never change the website."""
import argparse, collections, datetime as dt, html, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PAGES="https://proferprogra.github.io/profer-showcase/"
SITE="https://modern-works-catalog-45.dociledoor16.chatgpt.site/"
REPO="https://github.com/ProferProgra/profer-showcase"
PROFILE="https://github.com/ProferProgra/ProferProgra"
RAW="https://raw.githubusercontent.com/ProferProgra/profer-showcase/main/"
GROUPS=[("Сайты","Websites","websites"),("Каталоги","Catalogs","catalogs"),("Аналитика","Analytics","analytics"),("Дизайн","Design","design"),("Калькуляторы","Calculators","calculators"),("Управление","Management","management"),("Документы","Documents","documents"),("Из портфолио","Portfolio selection","portfolio")]
MOTION={"palette-lab":"palette-motion.gif","traffic-scope":"traffic-motion.gif","task-board":"task-motion.gif"}
FEATURED=["lumen-orbit-observatory","serein-paper-press","switchyard-cycle-workshop","rainline-water-dashboard","morrow-exhibit-kit","driftwood-audio-shop"]
EN={
'lumen-orbit-observatory':'Fictional observatory website with session filters and an offline visit plan.',
'serein-paper-press':'Independent fictional press with curated titles, editorial notes and a local reading list.',
'switchyard-cycle-workshop':'Fictional cycle workshop with service packages, an estimate and exportable checklist.',
'driftwood-audio-shop':'Audio accessory catalog with comparison, quantity controls and export.',
'rainline-water-dashboard':'Water use dashboard with weekly comparison and CSV export.',
'kiln-color-proof':'Ceramic glaze swatches, lighting changes and SVG sample export.',
'relay-shift-planner':'Shift planning with overlap validation and export.',
'paper-trail-costs':'Expense statement with editable lines, totals, print and CSV.',
'sunward-array-estimate':'Educational solar energy estimator with monthly breakdown and CSV.',
'morrow-exhibit-kit':'Exhibition identity concept with three formats, three palettes and SVG export.',
'tide-house':'Boutique retreat website with room choice, price calculator and downloadable stay plan.',
'clay-objects':'Ceramics storefront with product details, filters, sorting and a persistent cart.',
'afterlight':'Music and light art festival site with agenda, favorites and demo ticket calculation.',
'tender-estimator':'Estimate workload, reserve and total project cost.',
'print-run':'Calculate print quantities, setup fees and discounts.',
'market-margin':'Explore unit economics with sample data.',
'event-budget':'Plan a small event budget.',
'renovation':'Estimate floor area and material reserves.',
'delivery-cost':'Explore a delivery quote by distance and weight.',
'time-canvas':'Calculate project duration from team capacity.',
'subscription-model':'Model monthly subscription revenue.',
'asset-spacing':'Calculate responsive grid column widths and spacing.',
'atelier-menu':'Fictional café menu with filters and a basket.',
'book-scout':'Fictional books, genres and a reading list.',
'nord-stock':'Miniature product storefront with categories and a basket.',
'space-rent':'Explore sample venues and shortlist them.',
'motion-library':'Browse motion concept scenes by type and length.',
'workshop-pass':'Browse and shortlist sample educational events.',
'traffic-scope':'Explore sample traffic across channels.',
'sales-scope':'Compare sample sales across categories.',
'energy-monitor':'Simulate energy use across a space.',
'media-lens':'Compare sample video views across formats.',
'project-pulse':'Visualize sample team workload over time.',
'stock-vision':'Explore stock levels and trends on sample data.',
'palette-lab':'Choose a color pair and check text contrast.',
'type-studio':'Test typography, sizes and line height.',
'poster-maker':'Build a sample exhibition poster.',
'social-frame':'Customize a social card with headline and color.',
'gradient-room':'Adjust a gradient and export CSS.',
'card-maker':'Create a business card with your own name and role.',
'layout-play':'Experiment with a modular grid and spacing.',
'task-board':'Create task cards and update their status.',
'lead-pipeline':'Practice moving sample inquiries through a CRM pipeline.',
'studio-review':'Review and manage creative draft feedback.',
'inventory-board':'Manage a sample stock board.',
'editorial-queue':'Manage publishing stages in a content queue.',
'booking-desk':'Organize sample appointments and reservations.',
'qa-board':'Track prototype review findings.',
'invoice-studio':'Generate a sample invoice from quantities and prices.',
'proposal-maker':'Assemble a sample project proposal.',
'brief-generator':'Build and export a project brief.',
'report-builder':'Create a short report with outcomes and next steps.',
'campaign-sheet':'Draft a campaign with goal, channel and message.',
'meeting-notes':'Structure a meeting summary and action items.',
'forma':'Furniture catalog with filters and favorites.',
'pulse':'Budget, chart and operations dashboard.',
'brief':'Project configurator and preliminary estimate.',
'brand':'Identity, components and CSS token workshop.',
'v9-obem':'Minimalist jewelry boutique, product catalog, favorites and basket.',
'v9-restore':'Material archive, site filters and an interactive restoration plan.',
'v9-sverka':'Compare registers, identify discrepancies and export CSV.',
'v9-falts':'Geometric identity inspired by paper folds.',
'new-motion-film':'A self-directed motion scene using city lights.'}
NAMES={'v9-obem':'OBYOM — silver studio','v9-restore':'SLOY — architectural restoration','v9-sverka':'Sverka — register comparison','v9-falts':'FALTS — bookbinding workshop','new-motion-film':'Night. City. Light.','tender-estimator':'Estimate'}
def esc(x): return html.escape(str(x),quote=True)
def projects():
    source=(ROOT/'lab/projects.js').read_text()
    pattern=r"^P\('([^']+)','([^']+)','([^']+)','([^']+)','([^']+)'[^\n]*"
    items=[]
    for m in re.finditer(pattern,source,re.M):
        ident,name,group,kind,desc=m.groups()
        href=re.search(r"href:'([^']+)'",m.group(0))
        route=href.group(1) if href else f"lab.html?project={ident}"
        preview=re.search(r"preview:'([^']+)'",m.group(0))
        static=preview.group(1) if preview else f"assets/previews/{ident}.webp"
        if preview and static!=f"demos/{ident}/cover.svg": raise ValueError(f"Unexpected custom cover: {ident}")
        if group not in [g[0] for g in GROUPS] or not (ROOT/static).is_file(): raise ValueError(f"Unrecognized or missing cover: {ident}")
        if href and not (ROOT/route).is_file(): raise ValueError(f"Missing demo: {route}")
        items.append(dict(id=ident,name=name,group=group,desc=desc,url=PAGES+route,cover=static,motion=f"assets/previews/{MOTION[ident]}" if ident in MOTION else None))
    # Any source format drift must stop publication rather than silently lose cards.
    if not items or len(items)!=len(re.findall(r"^P\(",source,re.M)): raise ValueError("Project source mismatch")
    source=(ROOT/'index.html').read_text()
    section=re.search(r'<section[^>]*\bid="portfolio"[^>]*>(.*?)</section>',source,re.S)
    if not section: raise ValueError("Portfolio section missing")
    for m in re.finditer(r'<a class="work" href="([^"]+)">.*?<img[^>]*src="([^"]+)"[^>]*>.*?<h3>(.*?)</h3>.*?<p>(.*?)</p></a>',section.group(1),re.S):
        url,cover,name,desc=m.groups(); ident=url.rsplit('/',1)[1].removesuffix('.html')
        if not url.startswith(SITE) or not (ROOT/cover).is_file(): raise ValueError("Invalid portfolio link or cover")
        items.append(dict(id=ident,name=html.unescape(name),group='Из портфолио',desc=html.unescape(desc),url=url,cover=cover,motion=None))
    if len(set(x['id'] for x in items))!=len(items): raise ValueError("Duplicate project")
    return items

def pic(prefix,alt):
    return f'<picture><source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="{prefix}assets/readme/header-dark.png"><source media="(prefers-reduced-motion: reduce)" srcset="{prefix}assets/readme/header-light.png"><source media="(prefers-color-scheme: dark)" srcset="{prefix}assets/readme/header-dark.gif"><source media="(prefers-color-scheme: light)" srcset="{prefix}assets/readme/header-light.gif"><img src="{prefix}assets/readme/header-dark.png" width="100%" alt="{alt}"></picture>'

def cover(p,prefix,moving):
    name=esc(p['name'])
    image=f'<img width="100%" src="{prefix}{p["cover"]}" alt="{name}">'
    if p['motion'] and moving:
        image=f'<picture><source media="(prefers-reduced-motion: reduce)" srcset="{prefix}{p["cover"]}"><img width="100%" src="{prefix}{p["motion"]}" alt="{name}"></picture>'
    return f'<a href="{esc(p["url"])}">{image}</a>'

def table(items,prefix,en=False,moving=False):
    parts=['<table>']
    for i in range(0,len(items),2):
        parts.append('<tr>')
        for p in items[i:i+2]:
            name=esc(NAMES.get(p['id'],p['name']) if en else p['name'])
            desc=esc(EN.get(p['id'],f"Original description (RU): {p['desc']}") if en else p['desc'])
            parts.append(f'<td valign="top" width="50%">{cover(p,prefix,moving)}<br><strong><a href="{esc(p["url"])}">{name}</a></strong><br><sub>{desc}</sub></td>')
        if len(items[i:i+2])==1: parts.append('<td width="50%"></td>')
        parts.append('</tr>')
    parts.append('</table>')
    return '\n'.join(parts)

def nav(items,prefix,en,profile):
    dest=REPO+('/blob/main/README.en.md' if en else '') if profile else ''
    links=[]
    for ru,eng,key in GROUPS:
        number=sum(p['group']==ru for p in items)
        links.append(f'<a href="{dest}#{key}">{eng if en else ru}{"" if profile else f" ({number})"}</a>')
    return '<div align="center">'+' &nbsp;·&nbsp; '.join(links)+'</div>'

def summary_strip(prefix):
    return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{prefix}assets/readme/summary-dark.svg"><img src="{prefix}assets/readme/summary-light.svg" width="100%" alt="Current total projects, interactive demos, and demo categories"></picture>'

def recent_entries(items):
    # Identify when each project first appeared in the tracked public source.
    # This does not use private history, author metadata, or fabricated dates.
    def git(*args):
        r=subprocess.run(['git','-C',str(ROOT),*args],text=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
        return r.stdout if r.returncode==0 else ''
    matches={}
    current={p['id'] for p in items}
    for index,line in enumerate(git('log','--reverse','--format=%H%x09%cs','--','lab/projects.js','index.html').splitlines()):
        sha,day=line.split('\t',1)
        js=git('show',sha+':lab/projects.js')
        page=git('show',sha+':index.html')
        ids=re.findall(r"^P\('([^']+)'",js,re.M)
        ids+=re.findall(r'<a class="work" href="https://modern-works-catalog-45\.dociledoor16\.chatgpt\.site/work/([^"]+)\.html"',page)
        for ident in ids:
            if ident in current and ident not in matches: matches[ident]=(index,day)
    # If several projects were imported together, don't invent a finer date.
    sorted_items=sorted((p for p in items if p['id'] in matches),key=lambda p:(matches[p['id']][0],p['id']),reverse=True)
    return [(p,matches[p['id']][1]) for p in sorted_items[:10]]

def render(items,en=False,profile=False,recent=()):
    prefix=RAW if profile else ''
    n=len(items); demo=sum(p['group']!='Из портфолио' for p in items)
    translation=(PROFILE if profile else REPO)+('/blob/main/README.md' if en else '/blob/main/README.en.md')
    featured=[next(p for p in items if p['id']==i) for i in FEATURED if any(p['id']==i for p in items)]
    site_label='Official website' if en else 'Официальный сайт'
    lab_label='Live demos' if en else 'Интерактивные демо'
    brief_label='Project brief' if en else 'Обсудить проект'
    language='RU' if en else 'EN'
    intro='Digital product design and development. Browse the work, try the demos or start with a project brief.' if en else 'Дизайн и разработка цифровых продуктов. Смотрите работы, пробуйте демо или начните с брифа.'
    count=(f'{n} works · {demo} interactive demos' if en else f'{n} работ · {demo} интерактивных демо') if not profile else ('Public projects and interactive demos' if en else 'Публичные работы и интерактивные демо')
    lines=[f'<div align="center"><a href="{SITE}">{pic(prefix,"Profer Studio — Design. Engineering. Experience.")}</a></div>','',f'<div align="center"><strong>{intro}</strong><br><br><a href="{SITE}">{site_label}</a> &nbsp;·&nbsp; <a href="{PAGES}">{lab_label}</a> &nbsp;·&nbsp; <a href="{PAGES}#brief">{brief_label}</a> &nbsp;·&nbsp; <a href="{translation}">{language}</a></div>','',summary_strip(prefix),'', '## '+('Explore by category' if en else 'Найти работу по направлению'),nav(items,prefix,en,profile),'','## '+('Featured projects' if en else 'Избранные проекты'),table(featured,prefix,en,True),'',f'[**'+('Browse the complete visual catalog' if en else 'Открыть полный визуальный каталог')+f'**]({REPO+("/blob/main/README.en.md" if en else "") if profile else "#catalog"}) · ['+('Open the interactive gallery' if en else 'Открыть интерактивную витрину')+f']({PAGES}#works)','']
    if profile:
        lines += [f'[{"Recent additions" if en else "Последние добавления"}]({REPO+("/blob/main/README.en.md" if en else "")}#recent)','']
    else:
        lines += ['<a name="recent"></a>','## '+('Recent additions' if en else 'Последние добавления'),('Projects most recently added to the public catalog, based on repository history.' if en else 'Работы, которые недавно появились в публичном каталоге. Даты берутся из истории репозитория.'),'']
        for p,day in recent:
            name=NAMES.get(p['id'],p['name']) if en else p['name']
            lines.append(f'- [{name}]({p["url"]}) — {day}')
        if not recent: lines += [('Recent additions will appear after the first repository-history refresh.' if en else 'Подборка появится после обновления по истории репозитория.')]
        lines += ['']
    if not profile:
        lines+=['<a name="catalog"></a>' ,'## '+('Complete visual catalog' if en else 'Полный визуальный каталог'),('Expand a category to see original covers and open any project.' if en else 'Раскройте нужную категорию: каждая обложка и название ведут на конкретную работу.'),'']
        for ru,eng,key in GROUPS:
            arr=[p for p in items if p['group']==ru]
            # Keep featured images at top; the rest expand on demand for fast initial loading.
            lines += [f'<a name="{key}"></a>',f'### {eng if en else ru} · {len(arr)}',f'<details><summary>{("Show" if en else "Показать")} {len(arr)} {("works" if en else "работ")}</summary>','',table(arr,prefix,en,False),'','</details>','']
    lines+=['## '+('Public showcase activity' if en else 'Активность открытой витрины'),f'<a href="{REPO}/commits/main/"><picture><source media="(prefers-color-scheme: dark)" srcset="{prefix}assets/readme/activity-dark.svg"><img src="{prefix}assets/readme/activity-light.svg" width="100%" alt="Commit activity in the public showcase only"></picture></a>','',('Only commits in this public showcase; private repositories are excluded.' if en else 'Только изменения публичной витрины; частные репозитории не учитываются.'),'','## '+('Start a project' if en else 'Начнём с задачи'),('Websites and apps · Visual identity · Automation · Documents and analytics · Graphics and motion.' if en else 'Сайты и приложения · Айдентика · Автоматизация · Документы и аналитика · Графика и motion.'),'',f'[**{brief_label}**]({PAGES}#brief) · [Freelancium](https://freelancium.ru/u/proferstudio) · [CONTRACTIS](https://contractis.ru/profile/1663?view=performer) · [{site_label}]({SITE})','',('Select a direction and describe your task. The brief is downloaded or copied; it never sends your data automatically.' if en else 'Выберите направление и опишите задачу. Бриф скачивается или копируется; данные автоматически не отправляются.'),'','---',('The showcase consists of self-directed concepts and demonstrations using sample data; these are not claimed as client commissions.' if en else 'В витрине представлены самостоятельные концепты и демонстрации на условных данных, а не заявленные клиентские заказы.'),'']
    if not profile:
        lines += ['<details>','<summary>'+('Local preview' if en else 'Локальный запуск')+'</summary>','','```bash','python3 -m http.server 8080','```','','http://localhost:8080','','</details>','']
    return '\n'.join(lines)

def summary_images(items):
    demo=[x for x in items if x['group']!='Из портфолио']
    data=[(len(items),'Works / Работ'),(len(demo),'Live demos / Демо'),(len(set(x['group'] for x in demo)),'Fields / Направлений')]
    for theme in ['light','dark']:
        bg,ink,muted,rule=('#EEF1F2','#1D2B33','#52636C','#CED8DC') if theme=='light' else ('#152630','#F6F6F4','#B5C2C8','#344A54')
        parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="108" viewBox="0 0 1120 108" role="img"><rect width="1120" height="108" rx="8" fill="{bg}"/>']
        for j,(number,label) in enumerate(data):
            x=32+j*373
            if j: parts.append(f'<path d="M{x-15} 22V86" stroke="{rule}"/>')
            parts.append(f'<text x="{x}" y="52" font-family="Arial,sans-serif" font-size="39" font-weight="bold" fill="{ink}">{number}</text><text x="{x}" y="80" font-family="Arial,sans-serif" font-size="16" fill="{muted}">{label}</text>')
        parts.append('</svg>')
        (ROOT/f'assets/readme/summary-{theme}.svg').write_text(''.join(parts)+'\n')

def activity(date_lines,today):
    # Counts actual dated public commits, excluding automated rendering commits.
    days=[today-dt.timedelta(days=i) for i in reversed(range(28))]
    counts=collections.Counter(dt.date.fromisoformat(line[:10]) for line in date_lines if line.strip())
    values=[counts[d] for d in days]; top=max(1,max(values)); total=sum(values)
    for theme in ['light','dark']:
        bg,ink,muted,blank,gold,bar=('#EEF1F2','#1D2B33','#52636C','#CED8DC','#946C37','#587784') if theme=='light' else ('#152630','#F6F6F4','#B5C2C8','#344A54','#D3AE74','#7593A1')
        parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="246" viewBox="0 0 1120 246" role="img" aria-label="{total} commits in the public showcase in the last 28 days">',f'<rect width="1120" height="246" rx="10" fill="{bg}"/>',f'<text x="36" y="43" font-family="Arial,sans-serif" font-size="23" font-weight="bold" fill="{ink}">Public showcase</text>',f'<text x="36" y="72" font-family="Arial,sans-serif" font-size="16" fill="{muted}">28 days of repository commits</text>',f'<text x="1082" y="48" text-anchor="end" font-family="Arial,sans-serif" font-size="30" font-weight="bold" fill="{ink}">{total} commits</text>',f'<text x="1082" y="72" text-anchor="end" font-family="Arial,sans-serif" font-size="15" fill="{muted}">Actual recorded changes</text>']
        for i,v in enumerate(values):
            x=36+i*37.5; h=8+round(90*v/top) if v else 8; color=bar if v else blank
            parts.append(f'<rect x="{x}" y="{181-h}" width="28" height="{h}" rx="3" fill="{color}"><title>{days[i]}: {v} commits</title></rect>')
        # Sweeping marker highlights the timeline, without altering the measured bars.
        parts += [f'<style>@media(prefers-reduced-motion:reduce){{.cursor{{display:none}}}}</style><g class="cursor"><circle cy="195" cx="36" r="4" fill="{gold}"><animate attributeName="cx" from="36" to="1074" dur="4s" repeatCount="1" fill="freeze"/></circle></g>',f'<text x="36" y="224" font-family="Arial,sans-serif" font-size="15" fill="{muted}">{days[0].isoformat()}</text>',f'<text x="1082" y="224" text-anchor="end" font-family="Arial,sans-serif" font-size="15" fill="{muted}">{days[-1].isoformat()} UTC</text>','</svg>']
        (ROOT/f'assets/readme/activity-{theme}.svg').write_text(''.join(parts)+'\n')

def main():
    p=argparse.ArgumentParser();p.add_argument('--dates',type=Path);p.add_argument('--as-of',type=dt.date.fromisoformat);p.add_argument('--profile-out',type=Path);a=p.parse_args()
    items=projects()
    recent=recent_entries(items)
    if not any(x['group']=='Из портфолио' for x in items): raise ValueError("Missing external portfolio selection")
    for en,path in [(False,'README.md'),(True,'README.en.md')]:
        (ROOT/path).write_text(render(items,en,recent=recent))
        if a.profile_out:
            a.profile_out.mkdir(exist_ok=True,parents=True)
            (a.profile_out/path).write_text(render(items,en,True))
    dates=a.dates.read_text().splitlines() if a.dates else subprocess.check_output(['git','-C',str(ROOT),'log','--format=%cs','--invert-grep','--grep=^chore: refresh public showcase'],text=True).splitlines()
    summary_images(items)
    activity(dates,a.as_of or dt.datetime.now(dt.timezone.utc).date())
    print(f"Rendered {len(items)} unique works in RU and EN; {len(dates)} public commit records")
if __name__=='__main__': main()

