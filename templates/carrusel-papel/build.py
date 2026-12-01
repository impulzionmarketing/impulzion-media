import asyncio, math, pathlib
from playwright.async_api import async_playwright
D = pathlib.Path(__file__).parent

def burst(n=14, r1=100, r2=58):
    pts = []
    for i in range(2*n):
        r = r1 if i % 2 == 0 else r2
        a = math.pi*i/n - math.pi/2
        pts.append(f"{r*math.cos(a):.1f},{r*math.sin(a):.1f}")
    return " ".join(pts)

CHK = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="5 12.5 10 17 19 7"/></svg>'
BOOK = '<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"><path d="M6 3h12v18l-6-4-6 4z"/></svg>'
SEND = '<svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"><path d="M21 3 3 10.5l7 2.5 2.5 7z"/><path d="M21 3 10 13"/></svg>'
CUR = '<svg width="90" height="90" viewBox="0 0 24 24"><path d="M5 3l14 8-6 1.5L10 19z" fill="#fff" stroke="#0a0a0a" stroke-width="1.4" stroke-linejoin="round"/></svg>'

def item(n, label, pre, hl, post, card, caption, rot):
    return f'''<section class="slide" id="s{n}">
  <div class="cap" style="position:absolute;left:84px;top:96px">métrica #{n-1}: <b style="font-weight:700">{label}</b></div>
  <div class="h" style="position:absolute;left:84px;top:196px;font-size:84px;width:930px">{pre}<span class="sel">{hl}</span>{post}</div>
  <div class="card" style="left:150px;top:520px;width:780px;height:540px;transform:rotate({rot}deg);padding:56px">{card}</div>
  <div class="cap" style="position:absolute;left:84px;top:1140px;width:820px;font-size:38px">{caption}</div>
  <div class="next">&gt;&gt;&gt;</div>
</section>'''

items = [
 item(2,"mensajes y DMs","Cada mensaje es alguien ","levantando la mano","",
  '<div class="num" style="color:rgba(255,255,255,.6);margin-bottom:34px">Mensajes · 3 nuevos</div>'
  '<div class="bub">Hola, ¿cuánto cuesta?</div><div class="bub">¿Tienen disponibilidad esta semana?</div>'
  '<div class="bub me">¡Claro! Te comparto la info 🙌</div>',
  "Si tus posts no generan mensajes, informan pero no venden.",-4),
 item(3,"guardados y compartidos","Lo guardan si ","les sirvió","",
  f'<div class="num" style="color:rgba(255,255,255,.6);margin-bottom:44px">Interacciones que valen</div>'
  f'<div class="row" style="margin-bottom:34px"><div class="ic">{BOOK}</div><div><div style="font-family:Space Grotesk;font-weight:700;font-size:56px">Guardar</div><div style="font-size:28px;color:rgba(255,255,255,.65)">“lo voy a usar después”</div></div></div>'
  f'<div class="row"><div class="ic">{SEND}</div><div><div style="font-family:Space Grotesk;font-weight:700;font-size:56px">Compartir</div><div style="font-size:28px;color:rgba(255,255,255,.65)">“mira, esto te sirve”</div></div></div>',
  "Y si lo comparten, te están recomendando. Los dos valen más que un like.",4),
 item(4,"clics a WhatsApp o sitio","El paso entre ","“me interesa”"," y “quiero comprar”",
  f'<div class="num" style="color:rgba(255,255,255,.6);margin-bottom:60px">Botón en tu perfil</div>'
  f'<div style="position:relative;display:inline-block"><span class="btnw">Enviar WhatsApp →</span><div style="position:absolute;right:-60px;bottom:-70px">{CUR}</div></div>'
  '<div style="font-size:30px;color:rgba(255,255,255,.65);margin-top:110px">Revisa cuántos clics recibe cada semana.</div>',
  "Si nadie hace clic, el problema puede estar en tu llamada a la acción.",-3),
 item(5,"clientes que llegaron por redes","La métrica que ","paga la renta","",
  f'<div style="font-family:Space Grotesk;font-weight:700;font-size:46px;margin-bottom:16px">¿Cómo nos conociste?</div>'
  f'<div class="opt"><span class="c"></span>Recomendación</div><div class="opt on"><span class="c">{CHK}</span>Instagram o Facebook</div><div class="opt"><span class="c"></span>Google</div>',
  "Pregúntalo a cada cliente nuevo y anótalo. Sin este dato, todo lo demás es suposición.",3),
]

html = (D/"slides.html").read_text(encoding="utf-8").replace("ITEMS","\n".join(items)).replace("BURST",burst())
(D/"out.html").write_text(html,encoding="utf-8")

async def main():
    out = D/"png"; out.mkdir(exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1080,"height":1350})
        await pg.goto((D/"out.html").as_uri()); await pg.wait_for_timeout(900)
        for n in range(1,8):
            await pg.locator(f"#s{n}").screenshot(path=str(out/f"slide-{n:02d}.png"))
        await b.close()
asyncio.run(main())
from PIL import Image
fs=[Image.open(D/f"png/slide-{i:02d}.png").convert("RGB") for i in range(1,8)]
W,H=330,412; g=Image.new("RGB",(W*4+50,H*2+30),"#bbb")
for k,im in enumerate(fs): g.paste(im.resize((W,H)),(10+(k%4)*(W+10),10+(k//4)*(H+10)))
g.save(D/"vista-previa.png"); print("ok")
