#!/usr/bin/env python3
"""Generate ats/index.html from index.html (single source of content).
Edit index.html only; run `python3 build.py` to refresh the ATS page."""
import re, html, sys, pathlib
from html.parser import HTMLParser
root = pathlib.Path(__file__).parent
src = (root/"index.html").read_text(encoding="utf-8")

class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.blocks=[]; s.cur=None; s.stack=[]; s.skip=0; s.inli=False
    def handle_starttag(s,t,a):
        a=dict(a); c=a.get("class","") or ""
        if t in("script","style","svg","head","title"): s.skip+=1; return
        if s.skip: return
        if a.get("id")=="author-name": s.cur=["name",""]
        elif a.get("id")=="headline": s.cur=["headline",""]
        elif t in("h2","h3"): s.cur=[t,""]
        elif t=="p" and "location" in c: s.cur=["loc",""]
        elif t=="p" and s.cur is None: s.cur=["p",""]
        elif t=="li":
            kind="li"
            s.cur=["li",""]
            s.stack.append(("li", "projects-table" in s.ctx() or "skills-table" in s.ctx()))
        elif t=="ul": s.stack.append(("ul",c))
        elif t=="span" and s.cur and s.cur[0]=="li" and ("project-name" in c or "skill-name" in c): s.cur.append("name")
        elif t=="span" and s.cur and s.cur[0]=="li" and ("project-desc" in c or "skill-desc" in c): s.cur.append("desc")
    def ctx(s): return " ".join(x[1] for x in s.stack if x[0]=="ul" and isinstance(x[1],str))
    def handle_endtag(s,t):
        if t in("script","style","svg","head","title"): s.skip-=1; return
        if s.skip: return
        if t=="ul" and s.stack and s.stack[-1][0]=="ul": s.stack.pop()
        if t=="li" and s.cur and s.cur[0]=="li":
            if s.stack and s.stack[-1][0]=="li": s.stack.pop()
            s.flush()
        elif t in("h2","h3","p") and s.cur and s.cur[0] in("name","headline","h2","h3","loc","p"): s.flush()
        elif t=="a" and s.cur and s.cur[0]=="name": s.flush()
    def handle_data(s,d):
        if s.skip or s.cur is None: return
        if s.cur[0]=="li" and len(s.cur)>2 and s.cur[2]=="name":
            s.cur[2:]=["name"]; s.cur.append("")
        s.cur[-1] += d
    def flush(s):
        if s.cur is None: return
        k=s.cur[0]
        if k=="li":
            parts=s.cur[1:]
            txt=" ".join(x.strip() for x in parts if x not in("name","desc") and x.strip())
            s.blocks.append(["li",txt])
        else:
            s.blocks.append([k,s.cur[1]])
        s.cur=None

# simpler, robust approach: regex over the content region
body = src.split('<div class="container content">',1)[1]
body = body.split('<h2 id="contact">')[0]
def clean(x):
    x=re.sub(r'<[^>]+>','',x); x=html.unescape(x)
    return re.sub(r'\s+',' ',x).strip()
head = re.search(r'id="headline">(.*?)</p>',src,re.S)
headline = clean(head.group(1)) if head else ""
title = re.search(r'id="author-name"[^>]*>(.*?)</a>',src,re.S)
name = clean(title.group(1)) if title else "Noah Robinson"
esc=lambda x: html.escape(x,quote=False)
out=[]
tok=re.compile(r'<(h2|h3)[^>]*>(.*?)</\1>|<p class="location">(.*?)</p>|<li>(.*?)</li>|<ul[^>]*>|</ul>|<p>(.*?)</p>',re.S)
open_ul=False
def li_text(raw):
    m=re.findall(r'<span class="(?:project|skill)-(?:name|desc)">(.*?)</span>',raw,re.S)
    if len(m)==2: return clean(m[0])+": "+clean(m[1])
    return clean(raw)
pending=None  # h3 awaiting location
def emit_h3():
    global pending
    if pending is not None:
        out.append(f'    <h3>{esc(pending)}</h3>'); pending=None
for m in tok.finditer(body):
    s=m.group(0)
    if m.group(1)=="h2":
        emit_h3()
        if open_ul: out.append('    </ul>'); open_ul=False
        out.append(f'\n    <h2>{esc(clean(m.group(2)))}</h2>')
    elif m.group(1)=="h3":
        emit_h3(); pending=clean(m.group(2))
    elif m.group(3) is not None:
        loc=clean(m.group(3)); mm=re.match(r'(.*?)\s*\(([^()]*)\)$',loc)
        place,dates=(mm.group(1),mm.group(2)) if mm else (loc,"")
        dsep=(' | '+esc(dates.replace(chr(8211),'-'))) if dates else ''
        if pending is not None:
            out.append(f'    <h3>{esc(pending)}{dsep}</h3>'); pending=None
            out.append(f'    <p class="location">{esc(place)}</p>')
        else: out.append(f'    <p class="location">{esc(loc)}</p>')
    elif m.group(4) is not None:
        emit_h3()
        if not open_ul: out.append('    <ul>'); open_ul=True
        out.append(f'      <li>{esc(li_text(m.group(4)))}</li>')
    elif s.startswith('</ul'):
        emit_h3()
        if open_ul: out.append('    </ul>'); open_ul=False
    elif m.group(5) is not None:
        emit_h3(); out.append(f'    <p>{esc(clean(m.group(5)))}</p>')
emit_h3()
if open_ul: out.append('    </ul>')
links=re.findall(r'href="https?://(?:www\.)?(linkedin\.com/in/[^"]+|github\.com/[^"]+|noah42\.com)"',src)
contact=" | ".join(["Berlin"]+list(dict.fromkeys(links)))
tpl=(root/"ats_template.html").read_text(encoding="utf-8")
page=tpl.replace("{{NAME}}",esc(name)).replace("{{HEADLINE}}",esc(headline)).replace("{{CONTACT}}",esc(contact)).replace("{{BODY}}","\n".join(out))
(root/"ats").mkdir(exist_ok=True)
(root/"ats"/"index.html").write_text(page,encoding="utf-8")
print("wrote ats/index.html")
