from pathlib import Path
import re,html,json
root=Path(__file__).resolve().parents[1]
src=root/'src'
urls={Path(k).stem:u for k,u in json.loads((root/'sources/urls.json').read_text()).items()}
urls.update(behlul='https://www.mobt3ath.com/uplode/book/book-3408.pdf',chat1='https://chatgpt.com/share/6b331f31-603c-83e8-84a0-02ab6fa4a6c6',chat2='https://chatgpt.com/share/6b331f22-6e10-83e8-b1e5-c67a98af8cd7',Anan='https://qurangallery.com/maktabah/book/1009/p/1007#p1054',Istiqsa='https://qurangallery.com/maktabah/book/6627/p/169#p283',Bidaya='https://qurangallery.com/maktabah/book/30097/p/6018#p6081')
def link(m):
 key,_,pg=m[2].partition('#')
 return '<a href="'+html.escape(urls[key])+('#page='+pg if pg else '')+'">'+m[1]+'</a>'
def inline(t):
 t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',html.escape(t))
 t=re.sub(r'(\d+[:/–]\d+(?:[–/]\d+)?)',r'<bdi dir="ltr">\1</bdi>',t)
 return re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,t)
def table(rows):
 out='<table>'
 for j,row in enumerate(rows):
  tag='td' if j else 'th'
  out+='<tr>'+''.join(f'<{tag}>'+inline(s.strip())+'</'+tag+'>' for s in row.strip('|').split('|'))+'</tr>'
 return out+'</table>'
def body(lines):
 out='';rows=[]
 for v in lines+['']:
  if v.startswith('|'):rows.append(v);continue
  if rows:out+=table(rows);rows=[]
  if not v:continue
  if v=='TREE':out+=tree_markup();continue
  if v.startswith(('~ جدول ','~ شكل ','~ كلمات مفتاحية','~ «ت»')):
   out+='<p class="ref caption">'+inline(v[2:])+'</p>';continue
  if v=='END':
   out+='<div class="end">إصدار ٣٫٠ · فحص المصادر بمساعدة الذكاء الاصطناعي في ٢٨ ديسمبر ٢٠٢٦ · تحرير النص ٢٩ ديسمبر ٢٠٢٦. أُعدّت الدراسة بمساعدة Codex. حدّد صاحب المشروع النموذج باسم <bdi>GPT-6.3 Astra</bdi>. لم يتسنّ التحقّق المستقل من الإصدار الفرعي أو من نماذج المحادثتين.</div>';continue
  for pre,tag in [('### ','h3'),('## ','h2'),('# ','h1'),('> ','blockquote'),('! ','p class="note"'),('~ ','p class="ref"'),('+ ','p class="lead"'),('* ','h1 class="big"'),('','p')]:
   if v.startswith(pre):
    out+=f'<{tag}>'+inline(v[len(pre):])+'</'+tag.split()[0]+'>';break
 return out
def digits(n):return str(n).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩"))
import csv
with (root/'sources/anchors.tsv').open(encoding='utf8') as f:
 scores={(r['النص'],r['محور المقابلة'],r['الموضع']):int(r['أطول تتابع']) for r in csv.DictReader(f,delimiter='\t')}
dani,athir='ابن اللبانة عند المقري','ابن الأثير'
def number(name,base,scope):
 return '—' if name==base else digits(scores[name,base,scope])
def tree_markup():
 text=(src/'tree.html').read_text()
 def pair(m):
  name=m[1]
  return '<span class="pair">ابن اللبانة '+number(name,dani,'المشهد')+'  ·  ابن الأثير '+number(name,athir,'المشهد')+'</span>'
 return re.sub(r'PAIR\[(.*?)\]',pair,text)
def matrix():
 # The map reproduces the rows and references of study table 5.
 section=(src/'study.md').read_text().split('~ جدول ٥  ·',1)[1].splitlines()[1:]
 rows=section[:10]
 assert '\n'.join(rows) in (src/'summary.md').read_text()
 assert [v.split('|')[1] for v in rows]==['الموضع','الدخول','فعل النهب','الاستغراق','الثياب','الخروج','الستر','النساء','المال','الزاد']
 return table(rows).replace('<table>','<table class="parallels">')+'<p class="sources">'+inline(section[10][2:])+'</p>'
def doc(n,title,parts):
 h='<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><title>'+title+'</title><link rel="stylesheet" href="layout.css"><body>'
 sections={2:'ملاحظات بادئَي البحث ودليل الشخصيات',5:'سؤال البحث وطريقة التحقيق',7:'روايات الشهود والمؤرخين',16:'مقارنة الألفاظ وطرق انتقال الخبر',27:'مناقشة الأدلة والنتائج',32:'المصادر والمراجع'} if n=='study' else {i+1:v for i,v in enumerate(['دليل الأسماء','شهادة ابن اللبانة','رواية ابن الأثير','النساء والبيوت','نتيجة المقارنة'])}
 def toc():
  return '<div class="contents"><b>الفهرس</b>'+''.join(f'<a href="#p{k}">{v}<span>{digits(k)}</span></a>'+('<a href="#p3" class="guidejump">دليل الأسماء وأسباب اختيارها<span>٣</span></a>' if n=='study' and k==2 else '') for k,v in sections.items())+'</div>'
 for j,part in enumerate(parts,1):
  lines=part.strip().splitlines();label,_,cls=lines[0].partition('|')
  sec=next((v for k,v in reversed(list(sections.items())) if k<=j),'الفهرس')
  txt=body(lines[1:]).replace('<p>TOC</p>',toc())
  chapter=''
  if n=='study' and j>1:
   txt=txt.replace('<h2>','<h3 class="subhead">').replace('</h2>','</h3>').replace('<h1>','<h2 class="pagetitle">').replace('</h1>','</h2>')
   if j in sections:chapter=f'<h1 class="chapter">{sec}</h1>'
  elif n=='study':txt=txt.replace('<h1 class="big">','<div class="big">').replace('</h1>','</div>').replace('<h2>','<b>').replace('</h2>','</b>')
  h+=f'<article id="p{j}" class="{n} {cls}"><header><span>{title}</span><span>{sec}</span></header><main>{chapter}{txt}</main><footer><span><bdi>{digits(j)}</bdi> من <bdi>{digits(len(parts))}</bdi></span></footer></article>\n'
 (src/(n+'.html')).write_text(h+'</body></html>')
for n,t in [('study','أخبار نهب إشبيلية في المصادر العربية'),('summary','خلاصة التحقيق في أخبار إشبيلية')]:
 if (src/(n+'.md')).exists():
  parts=(src/(n+'.md')).read_text().strip().split('\n---\n');doc(n,t,parts)
mapping=[('NafhTib','نفح الطيب'),('Anan','دولة الإسلام'),('Kamil','الكامل'),('NihayatArab','نهاية الأرب'),('Mucjib','المعجب'),('Dhakhira','الذخيرة'),('WafayatAcyan','الوفيات'),('Tibyan#188','التبيان'),('QanunTawil','قانون التأويل'),('Amaal#90','أعمال الأعلام'),('Ihata','الإحاطة'),('bayan#29','البيان المغرب'),('anwar#127','الأنوار الجلية'),('Srg','السرجاني'),('Sal','الصلابي'),('behlul','نداء بهلول')]
chart=(src/'map-template.html').read_text().replace('TREE',tree_markup()).replace('MATRIX',matrix())
for i in reversed(range(len(mapping))):
 k,name=mapping[i];chart=chart.replace('LINK'+str(i+1),inline(f'[{name}]({k})'))
(src/'map.html').write_text(chart)
def archive(n,title,subtitle):
 msgs=(root/'conversations'/(n+'.txt')).read_text().strip().split('==========')
 h='<!DOCTYPE html><html dir="rtl" lang="ar"><meta charset="utf-8"><title>'+title+'</title><link rel="stylesheet" href="layout.css"><style>@page{margin:17mm 17mm 18mm; @bottom-center{content:"'+title+'   ·   " counter(page,arabic-indic);font:11pt Amiri;color:#222}} body,html{background:#fff;font-size:13pt;line-height:1.55} h2,h3,h1{break-after:avoid} p{orphans:2;widows:2;margin-bottom:1.7mm;text-align:right;overflow-wrap:anywhere}table{font-size:11.5pt} td,th{padding:1.2mm 2mm;overflow-wrap:anywhere} h2{background:#eee;padding:1mm 3mm} h3{font-size:14pt} .minor{font-size:10pt;color:#435760} pre{white-space:pre-wrap;font:10pt/1.5 Arial}</style><body><h1>'+title+'</h1><p class="note">'+subtitle+' · <a href="'+urls[n]+'">فتح المحادثة</a></p>'
 for i,m in enumerate(msgs):
  who='السائل' if (i in (1,3,4,6,8,9) if n=='chat1' else i==0) else 'ChatGPT'
  h+=f'<h2>{i+1}   ·   {who}</h2>'
  rows=[];code=False
  m=re.sub(r':chatgpt-content-reference\{index="(\d+)"\}',r'〔\1〕',m)
  m=m.replace('&#x20;',' ')
  for line in m.strip().splitlines()+['']:
   if line.strip()=='---':h+='<hr>';continue
   if line.startswith('|') or '\t' in line:
    if not re.search('---',line):rows.append(line.replace('\t','|'))
    continue
   if rows:h+=table(rows);rows=[]
   if line.startswith('```'):
    h+='</pre>' if code else '<pre dir="ltr">'
    code=not code;continue

   if code:h+=html.escape(line)+'\n';continue
   if not line.strip():continue
   tag='h3' if re.match(r'^(#|[أاإثرتخس][^ ]{2,9}ً[اى]?[ :ـ]|[٠-٩0-9]+[.])',line) and len(line)<103 else 'p'
   s=html.escape(line.strip().lstrip('# '));s=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',s)
   s=re.sub(r'\[([^\]]*)\]\((https?://[^ )]+)\)',r'<a href="\2">\1</a>',s)
   s=re.sub(r'\*([^*]+)\*',r'<em>\1</em>',s)
   s=re.sub(r'\[([^\]]+)\]\(sandbox:/mnt/data/[^)]+\)',r'<bdi>\1</bdi>',s)
   if s.startswith('https://'):s='<a href="'+s+'">'+s+'</a>'
   h+=f'<{tag}>'+s+f'</{tag}>'
 (src/(n+'.html')).write_text(h+'</body></html>')
note='نُقل من سجل الحساب. الأرقام بين 〔 〕 مواضع إحالات الواجهة التي لم يُتح محتواها في التصدير. حُفظت صياغة المتحدثين دون تصحيح، وأُبقي نص الرسائل الخام في الأرشيف.'
archive('chat1','مصادر رواية ابن الأثير',note+' يبدأ السجل بجواب، وفي موضعين تتعاقب رسالتان للسائل من غير جواب ظاهر بينهما.')
archive('chat2','رواية نهب إشبيلية',note+' يتكرر معظم الجواب في بداية المحادثة الأخرى.')

# Local reader, with the unmodified archive PDFs kept separately.
for n in ('chat1','chat2'):
 page=(src/(n+'.html')).read_text()
 head,body=page.split('<body>')
 title=re.search('<title>(.*?)</title>',head)[1]
 head+='<meta name="viewport" content="width=device-width, initial-scale=1"><style>'+ (src/'reader.css').read_text()+'</style>'
 parts=body.split('<h2>')
 content='<body><nav><b>ChatGPT</b><a href="'+urls[n]+'">فتح المحادثة الأصلية ↗</a></nav><main>'+parts[0]
 parts[-1]=parts[-1].split('</body>')[0]
 for j,part in enumerate(parts[1:],1):
  label,msg=part.split('</h2>',1)
  user='السائل' in label
  msg=re.sub('〔([0-9]+)〕',r'<sup>〔\1〕</sup>',msg).replace('<p>&gt; ','<p class="quotation">')
  content+=f'<section class="{"user" if user else "reply"}" id="m{j}"><h2>{label}</h2>{msg}</section>'
 content+='</main></body></html>'
 (src/(n+'-reader.html')).write_text(head+content)
 import base64
 portable=(head+content).replace('<link rel="stylesheet" href="layout.css">','<style>'+(src/'layout.css').read_text()+'</style>')
 for font in (src/'fonts').glob('*.ttf'):
  portable=portable.replace('fonts/'+font.name,'data:font/ttf;base64,'+base64.b64encode(font.read_bytes()).decode())
 (root/'conversations'/(n+'-reader.html')).write_text(portable)
