# Ensaios complementares

Execute cada bloco em processo próprio com o adaptador indicado no [guia](README.md). Use o mesmo conjunto de recursos nas duas versões. Os blocos são registros de experimentos, sem integração com o pacote.

## Representação e segmentação

```python
from runtime import *
from unicodedata import normalize
import json,math
p=tm.DefaultResourcePool()
for path in sorted(Path('tests/inputs').glob('*.txt')):
 s=normalize('NFC',path.read_text())
 def medir(x):
  r=tm.no_palavras_metrics.values_for_text(Text(x),p).as_flat_dict()
  assert len(r)==152 and all(math.isfinite(v) for v in r.values())
  return r
 a=medir(s)
 for tag,x in [('NFD',normalize('NFD',s)),('CR',s.replace('\n','\r')),('repetido',s)]:
  b=medir(x) if tag!='CR' or x!=s else a
  print(json.dumps([path.stem,tag,a,b]),flush=True)
```

## Projeções redundantes

```python
from runtime import *
from itertools import permutations
import numpy as np
p=tm.DefaultResourcePool()
s=p.lsa_space()
for seq in ("Ana chegou cedo","O gato viu Maria","todos comem pão","João chegou tarde","casa azul bonita","Ana comeu pão","casa casa casa"):
 t2=seq.split()
 print(seq,[(w, s.word2vec(w).dtype, w.lower() in s._lsa_model) for w in t2])
 if 'casa casa' in seq:continue
 for u in (seq+"\n"+seq+"\n"+ "Maria dormiu",seq+"\n"+' '.join([t2[-1]]+t2[:-1])+"\nMaria dormiu"):
    t=Text(u)
    print(u.replace("\n","|"),p.lsa_spans(t))
a=['casa','gato','livro','viagem','tempo','hoje','carro','menina','criança','homem','pessoa','muito','perto','porta','nasceu','lugar','festa','cidade','tarde','vermelho','cedo','bom','ruim','grande','pequeno','feio','bonito','alto','outra','dinheiro','menino','terra','comida','aqui','nunca','ontem','foi','estava']
for n in [3,6,10]:
 dif=[]
 for x in a:
    for y in a:
        if x==y: continue
        t=Text(x+"\n"+" ".join([x]*n)+"\n"+y)
        v=p.lsa_spans(t)[-1]
        u=s.word2vec(x).astype(float)
        w=s.word2vec(y).astype(float)
        e=abs(u@w)/(np.linalg.norm(u)*np.linalg.norm(w))
        print("par",n,x,y,e,v);dif.append((abs(v-e),x,y,e,v))
 print(n,"max",max(dif),"maior que 0,01",sum(v[0]>.01 for v in dif),"total",len(dif))
```

## Classes lexicais e pontuação de exemplos

```python
from runtime import *
import numpy as np, json,contextlib,io
from sqlalchemy import text
from text_metrics.metrics import manual,manual_print
p=tm.DefaultResourcePool()
for c in ('EasyConjunctions','HardConjunctions'):
 m=getattr(manual,c)()
 for x in ('por isso que','bem como','ao passo que','entretanto','ainda que','por enquanto'):
  with contextlib.redirect_stdout(io.StringIO()): z=m.value_for_text(Text(x),p)
  print('conj',c,x,z)
for w in ['Andes','estado','dado','falado']:
 print(w,list(p.db_helper()._session.execute(text('select lemma,pos from delaf_words where word=:w'),{'w':w.lower()})))
for s,tags in [('Dorme cedo.',[('Dorme','V'),('cedo','ADV')]),('Ela vai dormir.',[('Ela','PROPESS'),('vai','VAUX'),('dormir','V')]),('Quero dormir.',[('Quero','V'),('dormir','V')])]:
 q=tm.DefaultResourcePool()
 q.register('tagged_words',lambda t:tags)
 q.register('tagged_sentences',lambda t:[tags+[('.','PU')]])
 print('fixo',s,M['hypernyms_verbs'].value_for_text(Text(s),q),manual_print.HypernymsVerbsManual().value_for_text(Text(s),q))
print('classes')
for path in sorted(Path('tests/inputs').glob('*.txt')):
 for w,tag in p.tagged_words(Text(path.read_text())):
  if tag not in ('NPROP','PCP'):continue
  target={'NPROP':'N+Pr','PCP':'V'}[tag]
  ls={l for l, in p.db_helper()._session.execute(text('select lemma from delaf_words where word=:w and pos=:pos'),{'w':w.lower(),'pos':target})}
  if len(ls)==1:print('lema',path.stem,w,tag,p.stemmer().get_lemma(w,tag),next(iter(ls)),flush=True)
```

## Recursos, revisão e inventários

```python
from runtime import *
import contextlib,io
from text_metrics.metrics import manual
from types import SimpleNamespace as S
for lista in (['alguém'],[]):
 p=tm.DefaultResourcePool()
 t=Text('Alguém veio.')
 p.register('tagged_words',lambda t:[('Alguém','PROSUB'),('veio','V')])
 p.register('pos_tagger',lambda:S(tagset=S(is_pronoun=lambda x:x[1]=='PROSUB')))
 p.register('tokens',lambda t:[['Alguém','veio','.']])
 p.register('pronomes_indefinidos',lambda:lista)
 p.register('all_tokens',lambda t:['Alguém','veio','.'] if lista else ['Alguém','veio.'])
 print('89',p.pronomes_indefinidos(),len(p.all_tokens(t)),[M[k].value_for_text(t,p) for k in ('indefinite_pronoun_ratio','indefinite_pronouns_diversity','punctuation_ratio')])
for x in ('Ele veio.','<disf>Ele veio.</disf>','Ele <disf>veio</disf>.'):
 print('115',x,Text(x,raw_as_xml=True,revised_content='').paragraphs)
p=tm.DefaultResourcePool()
import json
for n,m in enumerate([manual.EasyConjunctions(),manual.HardConjunctions()],1):
 inv=getattr(p,'conjuncoes_fund'+str(n))()
 print('inventário',n,json.dumps(inv))
```

## União dos inventários

```python
from runtime import *
import contextlib,io,json
from text_metrics.metrics import manual
p=tm.DefaultResourcePool()
p.register('all_words',lambda t:t.raw_content.split())
p.register('words_in_sents',lambda t:[t.raw_content.split()])
for n,m in enumerate([manual.EasyConjunctions(),manual.HardConjunctions()],1):
 ins=set()
 for v in ('original','corrigida'):
  for line in (D.parent/v/'contraste.txt').read_text().splitlines():
   if line.startswith('inventário '+str(n)):ins.update(json.loads(line.split(' ',2)[2]))
 for x in sorted(ins):
  if not x.strip():continue
  with contextlib.redirect_stdout(io.StringIO()):z=m.value_for_text(Text(x),p)
  print(n,x,z,sep='\t')
```

## Controles em commits intermediários

```python
from runtime import *
from text_metrics.metrics import manual_print
p=tm.DefaultResourcePool()
for s,tags in [('Dorme cedo.',[('Dorme','V'),('cedo','ADV')]),('Quero dormir.',[('Quero','V'),('dormir','V')]),('Ela deixou-lhes ontem um bilhete.',[('Ela','PROPESS'),('deixou-lhes','PROPESS'),('ontem','ADV'),('um','ART'),('bilhete','N')])]:
 q=tm.DefaultResourcePool()
 q.register('tagged_words',lambda t:tags)
 q.register('tagged_sentences',lambda t:[tags+[('.','PU')]])
 if s.startswith('Ela'): print(110,M['oblique_pronouns_ratio'].value_for_text(Text(s),q))
 else:print(119,s,M['hypernyms_verbs'].value_for_text(Text(s),q),manual_print.HypernymsVerbsManual().value_for_text(Text(s),q))
print(116,p.stemmer().get_lemma('Andes','NPROP'))
print(115,Text('<disf>Ele veio.</disf>',raw_as_xml=True,revised_content='').paragraphs)
print(109,M['punctuation_ratio'].value_for_text(Text('1.000,00'),p))
c=tm.Category([M['sentences']])
try:print(86,c.values_for_texts([]).as_array().shape)
except Exception as e:print(86,type(e).__name__)
try:print(117,c.values_for_texts([Text('Oi.',title='A',sentences='X')]).as_csv(class_attr='sentences').splitlines()[0])
except Exception as e:print(117,type(e).__name__)
q=tm.DefaultResourcePool()
q.register('tagged_sentences',lambda t:[[('Eu','PROPESS'),('vi','V')]])
c=manual_print.ManualPrint()
c.metrics=[manual_print.NumberOfWordsByPalavras()]
t=Text('Eu vi.')
try:print(118,c.values_for_text(t,q).as_flat_dict()['number_of_words_palavras'] is q.all_words(t))
except Exception as e:print(118,type(e).__name__)
```

## Saídas dos controles intermediários

Os arquivos foram obtidos de revisões intactas. Os números no início das linhas identificam as issues. A grade do pai de a60531f e a original coincidiram nas 4.218 linhas numéricas.

### [8580fbb](https://github.com/galdutro13/nilcmetrix/commit/8580fbb6be549cdd20a0bcb9dee06bd2c95c9eae)

```text
119 Dorme cedo. 0 set()
119 Quero dormir. 2.0 {('dormir', 2)}
110 0.5
116 andes
115 []
109 2.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [1eb5ddd](https://github.com/galdutro13/nilcmetrix/commit/1eb5ddd3c519f76761658409b02998b69234f421)

```text
119 Dorme cedo. 0 set()
119 Quero dormir. 2.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 2.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [210ee65](https://github.com/galdutro13/nilcmetrix/commit/210ee65c4fd43f668f84bbca03576133f34a92a7)

```text
119 Dorme cedo. 0 set()
119 Quero dormir. 2.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 2.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [7caa3b4](https://github.com/galdutro13/nilcmetrix/commit/7caa3b4b3b24b3fc7af5a28c780cb3aa8336a12a)

```text
119 Dorme cedo. 0 set()
119 Quero dormir. 2.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 2.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [9350f4d](https://github.com/galdutro13/nilcmetrix/commit/9350f4d3075df4b428ecdc67122033cf32ec502d)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 2.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [a94401d](https://github.com/galdutro13/nilcmetrix/commit/a94401d5ee510a268f8d80b259ef293a08050723)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [2d7dbcc](https://github.com/galdutro13/nilcmetrix/commit/2d7dbcc68b5168e01e6f04a8c67487d8b4b20aa3)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.5
116 andes
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [2ee5dfc](https://github.com/galdutro13/nilcmetrix/commit/2ee5dfc1ec70692161fcd2dc5fb907e423074e96)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.5
116 andar
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

Saída adicional da prova da #111

```text
False True True
outro vocábulo em outro pool 0.0
base {'lsa_adj_mean': 0.32411, 'lsa_adj_std': 0.26746, 'lsa_all_mean': 0.24887, 'lsa_all_std': 0, 'lsa_paragraph_mean': 0.32411, 'lsa_paragraph_std': 0.26746, 'lsa_givenness_mean': 0.32446, 'lsa_givenness_std': 0.26782, 'lsa_span_mean': 0.32589, 'lsa_span_std': 0.26924}
depois {'lsa_adj_mean': 0.29579, 'lsa_adj_std': 0.29579, 'lsa_all_mean': 0.19719, 'lsa_all_std': 0, 'lsa_paragraph_mean': 0.29579, 'lsa_paragraph_std': 0.29579, 'lsa_givenness_mean': 0.29579, 'lsa_givenness_std': 0.29579, 'lsa_span_mean': 0.29579, 'lsa_span_std': 0.29579}
mesmo texto {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0, 'lsa_paragraph_mean': 0.74263, 'lsa_paragraph_std': 0.16539, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281} {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0, 'lsa_paragraph_mean': 0.45401, 'lsa_paragraph_std': 0.45401, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281}
outro pool {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0, 'lsa_paragraph_mean': 0.74263, 'lsa_paragraph_std': 0.16539, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281}
```

### [83e03e5](https://github.com/galdutro13/nilcmetrix/commit/83e03e56edc34b32c73edbcf025b0bb8c2044243)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.0
116 andar
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

Saída adicional da prova da #111

```text
False True True
outro vocábulo em outro pool 0.0
base {'lsa_adj_mean': 0.32411, 'lsa_adj_std': 0.26746, 'lsa_all_mean': 0.24887, 'lsa_all_std': 0.24293, 'lsa_paragraph_mean': 0.32411, 'lsa_paragraph_std': 0.26746, 'lsa_givenness_mean': 0.32446, 'lsa_givenness_std': 0.26782, 'lsa_span_mean': 0.32589, 'lsa_span_std': 0.26924}
depois {'lsa_adj_mean': 0.29579, 'lsa_adj_std': 0.29579, 'lsa_all_mean': 0.19719, 'lsa_all_std': 0.27887, 'lsa_paragraph_mean': 0.29579, 'lsa_paragraph_std': 0.29579, 'lsa_givenness_mean': 0.29579, 'lsa_givenness_std': 0.29579, 'lsa_span_mean': 0.29579, 'lsa_span_std': 0.29579}
mesmo texto {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0.14072, 'lsa_paragraph_mean': 0.74263, 'lsa_paragraph_std': 0.16539, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281} {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0.14072, 'lsa_paragraph_mean': 0.45401, 'lsa_paragraph_std': 0.45401, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281}
outro pool {'lsa_adj_mean': 0.74263, 'lsa_adj_std': 0.16539, 'lsa_all_mean': 0.71464, 'lsa_all_std': 0.14072, 'lsa_paragraph_mean': 0.74263, 'lsa_paragraph_std': 0.16539, 'lsa_givenness_mean': 0.73037, 'lsa_givenness_std': 0.15314, 'lsa_span_mean': 0.75004, 'lsa_span_std': 0.17281}
```

### [e2d170b](https://github.com/galdutro13/nilcmetrix/commit/e2d170be644813783d5291c30d506cd6de6f9ed5)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.0
116 andar
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 TypeError
```

### [2d46861](https://github.com/galdutro13/nilcmetrix/commit/2d4686106c9cbd2a3ebfeedbdb72afaa9fb44365)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.0
116 andar
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 True
```

### [ae4e2a1](https://github.com/galdutro13/nilcmetrix/commit/ae4e2a1da276f06622daffa399d7303c9a5ca065)

```text
119 Dorme cedo. 2.0 set()
119 Quero dormir. 1.0 {('dormir', 2)}
110 0.0
116 andar
115 ['Ele veio.']
109 0.0
86 (1, 0)
117 title,sentences,sentences
118 True
```
