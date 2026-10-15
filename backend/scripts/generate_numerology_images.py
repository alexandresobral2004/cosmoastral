"""Gera as imagens simbólicas do relatório numerológico (public/numerologia/*.jpg).

Uso, dentro do container do backend (usa OPENAI_API_KEY do ambiente; custa centavos por imagem):
    python scripts/generate_numerology_images.py
As imagens saem em /tmp/img/*.png; depois converta para JPEG e copie para public/numerologia/
(ex.: sips -s format jpeg -s formatOptions 78 -Z 640 n5.png --out n5.jpg). As imagens não contêm
texto nem numerais: o número é desenhado pelo CSS do relatório.
"""
import os,base64,time,concurrent.futures as cf
from openai import OpenAI
c=OpenAI(api_key=os.environ["OPENAI_API_KEY"])
STYLE=("Elegant fine-art illustration for a premium numerology app, deep indigo-violet night sky background, "
       "luminous gold and soft orange accents, subtle star dust, refined minimalist sacred geometry, cinematic soft glow, "
       "high detail, centered composition, no text, no letters, no numerals, no watermark.")
S={
 "n2":"Symbolic image for the Pythagorean number 2: duality and union, two luminous orbs facing each other, a bridge of golden light joining them, mirrored halves in harmony.",
 "n3":"Symbolic image for the Pythagorean number 3: creativity and expression, a golden triangle from which three interlocking rings of light bloom like a flower, playful sparks.",
 "n4":"Symbolic image for the Pythagorean number 4: structure and stability, a perfectly built square foundation with four pillars of light holding a warm glowing cube.",
 "n5":"Symbolic image for the Pythagorean number 5: freedom and change, a compass rose with five flowing ribbons of golden light carried by wind, a path opening in many directions.",
 "n6":"Symbolic image for the Pythagorean number 6: harmony and care, a perfect hexagon of six interlaced circles like a flower of life, warm hearth-like glow at the center.",
 "n7":"Symbolic image for the Pythagorean number 7: introspection and wisdom, seven stars above perfectly still dark water reflecting a luminous spiral, silent observatory mood.",
 "n8":"Symbolic image for the Pythagorean number 8: direction and balance, a golden infinity lemniscate in balance, subtle scale and octagon geometry, a clear path of light.",
 "n9":"Symbolic image for the Pythagorean number 9: completion and universality, nine stars in a circle radiating ripples of light outward like a mandala, serene.",
 "n11":"Symbolic image for the master number 11: intuition, two parallel pillars of silver-violet moonlight forming a luminous gateway, a portal of inner vision.",
 "n22":"Symbolic image for the master number 22: the master builder, a grand golden arch and pyramid constructed entirely from lines of light, a cosmic blueprint taking shape.",
}
W={
 "hero":("Wide panoramic cosmic scene: a great wheel of nine radiant points connected by fine golden lines over an indigo galaxy, a map of destiny, majestic and calm.","1536x1024"),
 "nome":("Wide scene: a single golden thread of light weaving in a long elegant spiral through a field of stars, representing the letters of a name unfolding through a lifetime, no letters.","1536x1024"),
 "tempo":("Wide scene: three luminous arcs rising over a horizon like dawn, noon and dusk, representing the cycles of a life, deep indigo sky with golden light.","1536x1024"),
}
jobs=[(k,v+" "+STYLE,"1024x1024") for k,v in S.items()]+[(k,p+" "+STYLE,sz) for k,(p,sz) in W.items()]
os.makedirs("/tmp/img",exist_ok=True)
def run(job):
    k,p,sz=job
    for attempt in range(3):
        try:
            r=c.images.generate(model="gpt-image-1",prompt=p,n=1,size=sz,quality="medium")
            open(f"/tmp/img/{k}.png","wb").write(base64.b64decode(r.data[0].b64_json)); return k,"ok"
        except Exception as e:
            err=str(e)[:160]; time.sleep(4)
    return k,"ERRO "+err
with cf.ThreadPoolExecutor(4) as ex:
    for k,s in ex.map(run,jobs): print(k,s,flush=True)
print("FIM")
