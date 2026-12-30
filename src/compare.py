"""Line numbers identify the archived files, not arbitrary editions."""
from pathlib import Path
import itertools,re,csv
base=Path(__file__).resolve().parents[1]
cases=[('ابن اللبانة عند المقري','NafhTib',42279,42301),('ابن بسام','Dhakhira',20278,20284),('الفتح','QalaidCiqyan',548,561),('المراكشي','Mucjib',2151,2196),('ابن الأثير','Kamil',102667,102686),('ابن خلكان','WafayatAcyan',36513,36523),('النويري','NihayatArab',158832,158846),('الذهبي','SiyarAclamNubala',200401,200416),('ابن الخطيب','Ihata',9370,9382)]
def words(k):
 name,f,a,b=cases[k]
 s=' '.join((base/'sources/books'/(f+'.txt')).read_text().splitlines()[a-1:b])
 s=re.sub(r'PageV\d+P\d+|ms\d+|[ـً-ْ]','',s)
 return re.findall('[ء-غف-ي]+',re.sub('[إأآ]','ا',s).replace('ى','ي'))
W=list(map(words,range(len(cases))))
def grams(x,n):return {tuple(x[j:j+n]) for j in range(len(x)-n+1)}
with open(base/'sources/comparison.tsv','w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['النص الأول','الملف والأسطر','النص الثاني','الملف والأسطر','الرباعيات المشتركة المختلفة','طول أطول تطابق','مثال من أطول التطابقات'])
 for i,j in itertools.combinations(range(len(W)),2):
  def ident(m):
   name,k,a,b=cases[m];return [name,f'{k}.txt {a}-{b}']
  def match(n):return grams(W[i],n)&grams(W[j],n)
  n=1
  while match(n):n+=1
  w.writerow(ident(i)+ident(j)+[len(match(4)),n-1,' '.join(sorted(match(n-1))[0]) if n>1 else ''])

# Repeat the comparison for the clause group around the fall, retaining
# the original broad windows above as a separate, reproducible baseline.
from difflib import SequenceMatcher
def tokens(s):
 s=re.sub(r'PageV\d+P\d+|ms\d+|[ـً-ْ]','',s)
 return re.findall('[ء-غف-ي]+',re.sub('[إأآ]','ا',s).replace('ى','ي'))
# Locus bounds are lexical inclusive, not arbitrary fixed word counts.
bounds=[
 ('فشنت الغارة','ولا بغية مراد'),('فلما كان يوم','واجتهدت الفئتان في النزال'),
 ('حتى دخل البلد','وذهاب ملكه وارتحاله'),('فشنت الغارة','وأخذ هو قبضا باليد'),
 ('ودخله المرابطون','بلغة زاد'),('هجم عسكر','وقبض على المعتمد وأهله'),
 ('ودخله المرابطون','جميع أموالهم'),('هجم المرابطون','وأسروا المعتمد'),
 ('وكان دخول إشبيلية','وخرج ابن عباد'),('فشنت الغارة','وما هم بسكارى'),
 ('حاصر إشبيلية','وقبض على المعتمد'),('واقتحم','وقاده أسيرا')]
extended=cases+[('عنان','Anan',8953,8953),('ابن الأبار','Hulla',6143,6144),('ابن خلدون','Khald',92183,92187)]
ranges=[]
for i,(label,k,lo,hi) in enumerate(extended):
 book=base/'sources'/('studies' if k=='Anan' else 'books')/(k+'.txt')
 raw=' '.join(book.read_text().splitlines()[lo-1:hi])
 if k=='Anan':raw=raw.split('في قوله:')[-1]
 full=tokens(raw)
 if i<len(W):assert full==W[i]
 start,end=map(tokens,bounds[i])
 def locate(xs,seq,pos):
  return next(j for j in range(pos,len(xs)) if xs[j:j+len(seq)]==seq)
 a=locate(full,start,0);b=locate(full,end,a)+len(end)
 ranges.append((full,full[a:b]))
out=base/'sources'/'anchors.tsv'
with out.open('w',encoding='utf8',newline='') as stream:
 w=csv.writer(stream,delimiter='\t')
 w.writerow(['الموضع','النص','المصدر والأسطر','كلماته','محور المقابلة','كلمات المحور','الثنائيات','الثلاثيات','الرباعيات','أطول تتابع','مثال مطبّع','نص المقارنة بعد التطبيع'])
 for scope in (0,1):
  for i,(label,k,lo,hi) in enumerate(extended):
   x=ranges[i][scope]
   for j in (0,4):
    if i==j:continue
    y=ranges[j][scope];a,_,n=SequenceMatcher(None,x,y,autojunk=False).find_longest_match(0,len(x),0,len(y))
    w.writerow([['السياق','المشهد'][scope],label,f'{k}.txt {lo}-{hi}',len(x),extended[j][0],len(y),*[len(grams(x,z)&grams(y,z)) for z in (2,3,4)],n,' '.join(x[a:a+n]),' '.join(x)])
