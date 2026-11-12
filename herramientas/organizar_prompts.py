import csv, re, os, sys, shutil
csv.field_size_limit(10**9)
SRC_A, SRC_B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
P = os.path.join(OUT, 'prompts')
rows = [r for r in csv.DictReader(open(os.path.join(SRC_A,'prompts.csv'),encoding='utf-8'))]

cats = {
 'youtube-videos': ('Videos de YouTube', 'Guiones, ganchos, títulos, descripciones, Shorts, podcasts y narración',
   r'youtube|\bvideo|vlog|video script|screenwrit|storytell|shorts|reels?\b|tiktok|podcast|thumbnail|voice ?over|narrat|hook'),
 'imagenes-miniaturas': ('Imágenes y miniaturas', 'Prompts para generadores de imágenes, miniaturas, ilustración, logos, cómic',
   r'midjourney|dall-?e|stable diffusion|image generat|generate (an |a )?image|illustrat|thumbnail|logo|cartoon|comic|coloring|poster|photograph|portrait|render|art director|graphic design'),
 'marketing-redes': ('Marketing y redes sociales', 'Facebook, Instagram, TikTok, Pinterest, copywriting, SEO, anuncios',
   r'marketing|social media|instagram|facebook|pinterest|linkedin|tiktok|copywrit|advertis|\bads?\b|brand|\bseo\b|caption|hashtag|influencer|newsletter|email campaign|landing page'),
 'negocios-productos': ('Negocios y productos digitales', 'Emprendimiento, ventas, precios, clientes, análisis de datos',
   r'business|startup|product manager|digital product|sales|entrepreneur|pricing|customer|e-?commerce|etsy|gumroad|financ|data analy|data scien|excel|power ?bi|\bsql\b|consultant|market research|business plan'),
}
STRONG={'youtube-videos':r'youtube|video script|tiktok|podcast episode|shorts\b','imagenes-miniaturas':r'midjourney|dall-?e|stable diffusion|image prompt|thumbnail','marketing-redes':r'social media|instagram|copywrit|marketing campaign|\bseo\b','negocios-productos':r'digital product|small business|business plan|pricing strateg|e-?commerce|data analys'}
def md_escape_title(s): return s.replace('\n',' ').strip()
counts={}
for slug,(title,desc,pat) in cats.items():
    sel=[r for r in rows if r['for_devs']!='TRUE' and (re.search(pat, r['act'], re.I) or re.search(STRONG[slug], r['prompt'][:1500], re.I))]
    sel.sort(key=lambda r:r['act'].lower())
    d=os.path.join(P,slug); os.makedirs(d,exist_ok=True)
    counts[slug]=len(sel)
    with open(os.path.join(d,'README.md'),'w',encoding='utf-8') as f:
        f.write(f"# {title}\n\n{desc}.\n\n**{len(sel)} prompts** seleccionados de [prompts.chat](https://prompts.chat) (dominio público, CC0).\n\n")
        f.write("> 💡 Están en inglés porque así vienen de la fuente. Funcionan igual: cópialo, cambia lo que está entre comillas o corchetes y agrega al final **\"Responde en español latinoamericano.\"**\n\n")
        f.write("## Índice\n\n")
        for i,r in enumerate(sel,1):
            f.write(f"{i}. [{md_escape_title(r['act'])}](#p{i})\n")
        f.write("\n---\n\n")
        for i,r in enumerate(sel,1):
            body=r['prompt'].strip().replace('```','ˋˋˋ')
            f.write(f'<a id="p{i}"></a>\n### {i}. {md_escape_title(r["act"])}\n\n```text\n{body}\n```\n\n')
    with open(os.path.join(d,'prompts.csv'),'w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['act','prompt','type']); w.writeheader()
        for r in sel: w.writerow({'act':r['act'],'prompt':r['prompt'],'type':r['type']})

# full collection
d=os.path.join(P,'coleccion-completa'); os.makedirs(d,exist_ok=True)
shutil.copy(os.path.join(SRC_A,'prompts.csv'), os.path.join(d,'prompts.csv'))
shutil.copy(os.path.join(SRC_A,'PROMPTS.md'), os.path.join(d,'PROMPTS.md'))
counts['coleccion-completa']=len(rows)

# image prompts (es-419) from YouMind, split by category
txt=open(os.path.join(SRC_B,'README_es-419.md'),encoding='utf-8').read()
allp=txt[txt.index('## 📋 Todos los prompts'):]
entries=re.split(r'\n(?=### No\. \d+: )', allp)[1:]
keep={'Miniatura de YouTube':'miniaturas-youtube','Marketing de producto':'marketing-de-producto',
      'Cómic / Guion gráfico':'comic-historieta','Infografía / Visual educativo':'infografias-educativas',
      'Publicación en redes sociales':'publicaciones-redes'}
# exclude prompts that depict real public figures or named franchises
block=re.compile(r'Sam Altman|Haaland|Elon|Musk|Trump|Messi|Ronaldo|Taylor Swift|Pok[eé]mon|Disney|Marvel|Naruto|One Piece|Dragon Ball|Ghibli|Mario|Pikachu|Batman|Spider|Horus|Hermana de Batalla|Lady Death|Minecraft|Suica|Warhammer',re.I)
groups={v:[] for v in keep.values()}; skipped=[]
for e in entries:
    e=e.split('\n## ')[0].rstrip().rstrip('-').rstrip()
    m=re.match(r'### No\. \d+: (.+?) - (.+)',e)
    if not m or m.group(1) not in keep: continue
    head=e.split('#### 🖼️')[0]
    if block.search(head): skipped.append(m.group(2)); continue
    groups[keep[m.group(1)]].append(e)
names={'miniaturas-youtube':'Miniaturas de YouTube','marketing-de-producto':'Marketing de producto',
 'comic-historieta':'Cómic / historieta (ideal para E-Thinkcr for Kids)','infografias-educativas':'Infografías y visuales educativos',
 'publicaciones-redes':'Publicaciones para redes sociales'}
base=os.path.join(P,'imagenes-gpt-image-2'); os.makedirs(base,exist_ok=True)
idx=["# Prompts de imágenes en español (GPT Image 2)\n",
 "Prompts detallados en **español latinoamericano**, con imágenes de ejemplo y autor original. Fuente: [YouMind-OpenLab/awesome-gpt-image-2](https://github.com/YouMind-OpenLab/awesome-gpt-image-2), licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — se permite uso comercial **dando crédito**. Se omitieron categorías de retratos/avatares y los prompts con personas famosas o personajes con marca registrada.\n",
 "> 💡 Las partes `{argument name=\"...\" default=\"...\"}` son espacios para rellenar: reemplázalas por tu propio texto.\n",
 "| Categoría | Prompts |\n|---|---|"]
for slug,es in groups.items():
    with open(os.path.join(base,slug+'.md'),'w',encoding='utf-8') as f:
        f.write(f"# {names[slug]}\n\nFuente: [YouMind-OpenLab/awesome-gpt-image-2](https://github.com/YouMind-OpenLab/awesome-gpt-image-2) · CC BY 4.0 · Traducción al español de la fuente. Se renumeraron los prompts.\n\n---\n\n")
        for i,e in enumerate(es,1):
            f.write(re.sub(r'^### No\. \d+: [^-]+ - ',f'### {i}. ',e)+"\n\n---\n\n")
    idx.append(f"| [{names[slug]}]({slug}.md) | {len(es)} |")
    counts['img:'+slug]=len(es)
open(os.path.join(base,'README.md'),'w',encoding='utf-8').write('\n'.join(idx)+'\n')
print(counts); print('skipped:',skipped)
