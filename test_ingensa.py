"""Test flow for business #22 — INGENSA Ingeniería & Ensayos."""

import asyncio
import json
from pathlib import Path

from sqlalchemy import select

from autolanding.config.paths import results_dir_for
from autolanding.db.models import Business, BusinessStatus, UxAnalysis, LandingPage
from autolanding.db.session import get_session

BUSINESS_ID = 22
BIZ_NAME = "INGENSA - Ingenieria & Ensayos"

UX_ANALYSIS = {
    "issues": [
        "Diseño visualmente anticuado: fondos con texturas de red/tecnología que dificultan la lectura del contenido",
        "Sin jerarquía visual clara — todos los servicios tienen el mismo peso, el visitante no sabe qué es lo principal",
        "Tipografía pequeña e inconsistente, con uso excesivo de &nbsp; y caracteres especiales que ensucian el texto",
        "Sin CTA claros — no hay botones de 'Pedí presupuesto' o 'Contactanos' prominentes en las secciones de servicios",
        "La página es extremadamente larga sin navegación sticky ni forma de volver arriba",
        "Sin formulario de contacto visible — solo emails en el footer",
        "No hay WhatsApp a pesar de ser un canal clave para consultas B2B en Argentina",
        "Las imágenes (camiones, equipos) son pequeñas y no están optimizadas para comunicar profesionalismo",
        "Sin testimonios ni logos de clientes que generen confianza",
        "El badge de '30 años en el mercado' está perdido al medio de la página en vez de ser protagonista",
        "Sin versión mobile optimizada — el contenido se comprime y se vuelve ilegible",
        "Menú de navegación básico sin indicar la sección activa",
    ],
    "recommendations": [
        "Diseño limpio y profesional con fondo blanco, tipografía oscura y azul como color de marca",
        "Hero potente: '30 años de ingeniería de excelencia' con CTA a contacto",
        "Barra de confianza con métricas: 30+ años, clientes industriales, certificaciones",
        "Secciones de servicios con íconos claros y cards organizadas por área",
        "CTAs visibles en cada sección de servicio: 'Solicitar presupuesto'",
        "Formulario de contacto simple y directo",
        "Botón flotante de WhatsApp",
        "Sección de clientes/industrias atendidas para generar confianza",
        "Navegación sticky con links a cada sección",
        "Mobile-first, legible en cualquier dispositivo",
    ],
}

V0_PROMPT = """Create a professional, modern single-page landing for INGENSA - Ingeniería & Ensayos, an industrial engineering firm in Olavarría, Argentina with 30+ years of experience. Phone: 02284 50-2576. Email: info@ingensaolavarria.com.ar.

Core services: vehicle homologation & certification, non-destructive testing, pressure vessel design & testing, biomedical equipment certification, industrial parts sales.

Requirements:
- Single HTML file using Tailwind CSS CDN
- Professional B2B aesthetic: dark blue (#1E3A5F) + steel gray (#64748B) + white + amber accent (#F59E0B)
- Hero: '30 años de ingeniería de excelencia' with industrial feel
- Trust bar: 30+ años, certified quality, industrial expertise
- 4 service cards: Homologación Vehicular, Ensayos No Destructivos, Recipientes a Presión, Equipos Biomédicos
- Industries served section
- Simple contact form
- WhatsApp floating button
- All text in Argentine Spanish"""

REPORT_MD = """\
# Propuesta de mejora web — INGENSA Ingeniería & Ensayos

## Lo que funciona hoy

INGENSA tiene algo que muchas empresas no tienen: **30 años de trayectoria** y una gama de servicios técnicos muy completa — desde homologación vehicular hasta ensayos de recipientes a presión y certificación de equipos biomédicos. El sitio actual comunica todo eso, y eso es un gran punto de partida.

El problema es **cómo** lo comunica.

---

## Problemas detectados

### 1. Diseño desactualizado
Los fondos con texturas de "red tecnológica", las fuentes pequeñas y el layout irregular transmiten una imagen de empresa de otra época. Para un cliente industrial que busca un proveedor confiable, la primera impresión visual importa tanto como la capacidad técnica.

### 2. Todo tiene la misma importancia
Homologación vehicular, ensayos no destructivos, recipientes a presión, equipos biomédicos, venta de repuestos — todo aparece al mismo nivel en una página infinitamente larga. El visitante no sabe cuál es el servicio estrella ni por dónde empezar.

### 3. El badge de "30 años" está escondido
La credencial más poderosa que tiene INGENSA — tres décadas en el mercado — aparece perdida a mitad de la página, entre bloques de texto. Debería ser lo primero que se ve.

### 4. Sin forma fácil de contactar
No hay formulario de contacto visible. No hay WhatsApp. Los emails están solo en el footer. Un gerente de planta que necesita una homologación urgente **no va a scrollear hasta abajo para buscar un email** — va a ir al siguiente resultado de Google.

### 5. Sin prueba social
No hay logos de clientes, industrias atendidas ni testimonios. En el rubro industrial, saber que "tal cementera" o "tal empresa de transporte" confía en INGENSA vale más que cualquier descripción de servicios.

### 6. No está preparado para celulares
El sitio se comprime en mobile sin adaptarse. Textos ilegibles, imágenes cortadas, navegación difícil. Un porcentaje creciente de consultas B2B llegan desde el celular.

---

## Qué cambiamos y por qué

| Cambio | Impacto esperado |
|--------|-----------------|
| **Diseño profesional limpio** (azul oscuro + blanco) | Imagen de empresa seria y moderna, a la altura de la trayectoria |
| **Hero con "30 años"** como protagonista | Credibilidad instantánea desde el primer segundo |
| **4 cards de servicios** organizadas y claras | El visitante encuentra lo que busca en 5 segundos |
| **CTA "Solicitar presupuesto"** en cada sección | Reducción de fricción — de ver a contactar en 1 click |
| **Formulario de contacto** simple y directo | Más consultas, menos emails perdidos |
| **WhatsApp flotante** | Canal directo para consultas urgentes |
| **Sección de industrias atendidas** | Prueba social implícita — si atendemos a tu industria, entendemos tu problema |
| **Mobile-first** | Funciona perfecto en cualquier dispositivo |

---

## El resultado

La nueva página convierte la **experiencia de 30 años** y la **profundidad técnica** de INGENSA en una presentación clara, profesional y que genera consultas. En vez de una página interminable donde todo compite por atención, el visitante recorre un camino lógico:

1. **Quiénes somos** → 30 años de ingeniería industrial
2. **Qué hacemos** → 4 áreas de servicio, claras y directas
3. **Para quién** → industrias y sectores que atendemos
4. **Cómo contactar** → formulario + WhatsApp, siempre visible

---

## Próximos pasos

Si les interesa usar esta nueva página, respondenos y la dejamos lista con su dominio en menos de 24 horas. Sin compromiso.
"""

LANDING_HTML = """\
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>INGENSA — Ingeniería & Ensayos · 30 años de excelencia</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            navy: { DEFAULT: '#1E3A5F', light: '#2A4A73', dark: '#152C47' },
            steel: { DEFAULT: '#64748B', light: '#F1F5F9' },
            accent: { DEFAULT: '#F59E0B', dark: '#D97706' }
          }
        }
      }
    }
  </script>
  <style>html { scroll-behavior: smooth }</style>
</head>
<body class="font-sans text-gray-800 antialiased">

  <!-- Navbar -->
  <nav class="fixed top-0 w-full bg-white/95 backdrop-blur shadow-sm z-50">
    <div class="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
      <a href="#" class="text-xl font-extrabold text-navy">INGENSA<span class="text-steel text-sm font-normal ml-1">Ingeniería & Ensayos</span></a>
      <div class="hidden md:flex gap-6 text-sm font-medium text-gray-600">
        <a href="#servicios" class="hover:text-navy transition">Servicios</a>
        <a href="#nosotros" class="hover:text-navy transition">Nosotros</a>
        <a href="#industrias" class="hover:text-navy transition">Industrias</a>
        <a href="#contacto" class="hover:text-navy transition">Contacto</a>
      </div>
      <a href="#contacto" class="bg-accent hover:bg-accent-dark text-navy px-5 py-2 rounded-full text-sm font-bold transition shadow-md">
        Pedir presupuesto
      </a>
    </div>
  </nav>

  <!-- Hero -->
  <section class="bg-gradient-to-br from-navy-dark via-navy to-navy-light pt-28 pb-20 md:pt-36 md:pb-28 text-white">
    <div class="max-w-6xl mx-auto px-4 text-center">
      <div class="inline-block bg-accent/20 text-accent font-bold text-sm px-4 py-2 rounded-full mb-6">Olavarría, Buenos Aires</div>
      <h1 class="text-4xl md:text-6xl font-extrabold leading-tight mb-6">
        30 años de ingeniería<br>de excelencia
      </h1>
      <p class="text-lg md:text-xl text-blue-200 max-w-2xl mx-auto mb-10">
        Homologación vehicular, ensayos industriales, recipientes a presión y certificación de equipos biomédicos. Servicio profesional con respaldo técnico real.
      </p>
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <a href="#contacto" class="bg-accent hover:bg-accent-dark text-navy px-8 py-4 rounded-full text-lg font-bold transition shadow-lg">
          Solicitar presupuesto →
        </a>
        <a href="#servicios" class="border-2 border-white/30 hover:border-white text-white px-8 py-4 rounded-full text-lg font-semibold transition">
          Ver servicios
        </a>
      </div>
    </div>
  </section>

  <!-- Trust Bar -->
  <section class="bg-navy-dark text-white">
    <div class="max-w-6xl mx-auto px-4 py-6 grid grid-cols-1 md:grid-cols-4 gap-4 text-center">
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold text-accent">30+</span>
        <span class="text-sm font-semibold text-left leading-tight text-blue-200">Años en el<br>mercado</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold text-accent">ISO</span>
        <span class="text-sm font-semibold text-left leading-tight text-blue-200">Gestión de<br>calidad</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold text-accent">4</span>
        <span class="text-sm font-semibold text-left leading-tight text-blue-200">Áreas de<br>servicio</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold text-accent">24hs</span>
        <span class="text-sm font-semibold text-left leading-tight text-blue-200">Respuesta a<br>consultas</span>
      </div>
    </div>
  </section>

  <!-- Services -->
  <section id="servicios" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-navy mb-4">Nuestros servicios</h2>
      <p class="text-steel text-center max-w-xl mx-auto mb-14">Soluciones integrales de ingeniería para la industria y el transporte.</p>
      <div class="grid md:grid-cols-2 gap-8">

        <div class="bg-steel-light rounded-2xl p-8 hover:shadow-lg transition border border-gray-100">
          <div class="w-14 h-14 bg-navy text-white rounded-xl flex items-center justify-center text-2xl mb-5">🚛</div>
          <h3 class="font-bold text-xl text-navy mb-3">Homologación vehicular</h3>
          <ul class="text-steel text-sm space-y-2 mb-6">
            <li>• Diseño y habilitación de nuevas configuraciones de vehículos</li>
            <li>• Certificación de modificaciones según Ley de Tránsito</li>
            <li>• Habilitación motorhome, furgones, trailers O1/O2/O3</li>
            <li>• Habilitación mercancías peligrosas y plantas móviles ANMAC</li>
          </ul>
          <a href="#contacto" class="text-accent font-semibold text-sm hover:underline">Solicitar presupuesto →</a>
        </div>

        <div class="bg-steel-light rounded-2xl p-8 hover:shadow-lg transition border border-gray-100">
          <div class="w-14 h-14 bg-navy text-white rounded-xl flex items-center justify-center text-2xl mb-5">🔬</div>
          <h3 class="font-bold text-xl text-navy mb-3">Ensayos no destructivos</h3>
          <ul class="text-steel text-sm space-y-2 mb-6">
            <li>• Ultrasonido, hermeticidad, líquidos penetrantes</li>
            <li>• Partículas magnéticas y dureza</li>
            <li>• Protección catódica y jabalina puesta a tierra</li>
            <li>• Medición de variables eléctricas y gases en chimenea</li>
          </ul>
          <a href="#contacto" class="text-accent font-semibold text-sm hover:underline">Solicitar presupuesto →</a>
        </div>

        <div class="bg-steel-light rounded-2xl p-8 hover:shadow-lg transition border border-gray-100">
          <div class="w-14 h-14 bg-navy text-white rounded-xl flex items-center justify-center text-2xl mb-5">⚙️</div>
          <h3 class="font-bold text-xl text-navy mb-3">Recipientes a presión</h3>
          <ul class="text-steel text-sm space-y-2 mb-6">
            <li>• Diseño de tanques de aire, amoníaco, calderas, intercambiadores</li>
            <li>• Ensayos y habilitación ante OPDS y organismos</li>
            <li>• Prueba hidráulica y certificación periódica</li>
            <li>• Auditorías anuales de tolvas cementeras</li>
          </ul>
          <a href="#contacto" class="text-accent font-semibold text-sm hover:underline">Solicitar presupuesto →</a>
        </div>

        <div class="bg-steel-light rounded-2xl p-8 hover:shadow-lg transition border border-gray-100">
          <div class="w-14 h-14 bg-navy text-white rounded-xl flex items-center justify-center text-2xl mb-5">🏥</div>
          <h3 class="font-bold text-xl text-navy mb-3">Equipos biomédicos</h3>
          <ul class="text-steel text-sm space-y-2 mb-6">
            <li>• Diseño y certificación de cámaras hiperbáricas</li>
            <li>• Ensayos mecánicos y eléctricos periódicos</li>
            <li>• Diseño de redes de gases medicinales</li>
            <li>• Certificación integral de equipos biomédicos</li>
          </ul>
          <a href="#contacto" class="text-accent font-semibold text-sm hover:underline">Solicitar presupuesto →</a>
        </div>

      </div>
    </div>
  </section>

  <!-- About -->
  <section id="nosotros" class="py-20 bg-steel-light">
    <div class="max-w-4xl mx-auto px-4 text-center">
      <h2 class="text-3xl md:text-4xl font-bold text-navy mb-6">Sobre INGENSA</h2>
      <p class="text-steel leading-relaxed text-lg mb-8">
        Fundada en 1998 en Olavarría por el Ing. Luis María Arrién, INGENSA nació de la vocación por brindar servicios de ingeniería de excelencia. Con más de 30 años de trayectoria, combinamos formación técnica continua con un equipo comprometido y entrenado para resolver los desafíos más exigentes de la industria.
      </p>
      <p class="text-steel leading-relaxed">
        Contamos con gestión de calidad certificada y priorizamos un servicio diferencial: cada proyecto recibe atención personalizada y soluciones a medida.
      </p>
    </div>
  </section>

  <!-- Industries -->
  <section id="industrias" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-navy mb-14">Industrias que atendemos</h2>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-6 text-center">
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Transporte</p><p class="text-steel text-xs mt-1">Cargas y pasajeros</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Cementera</p><p class="text-steel text-xs mt-1">Tolvas y equipos</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Minería</p><p class="text-steel text-xs mt-1">Maquinaria pesada</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Salud</p><p class="text-steel text-xs mt-1">Equipos biomédicos</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Oil & Gas</p><p class="text-steel text-xs mt-1">Recipientes a presión</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Agro</p><p class="text-steel text-xs mt-1">Maquinaria agrícola</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Construcción</p><p class="text-steel text-xs mt-1">Equipos de izaje</p></div>
        <div class="p-6 rounded-xl bg-steel-light"><p class="font-semibold text-navy">Manufactura</p><p class="text-steel text-xs mt-1">Instalaciones industriales</p></div>
      </div>
    </div>
  </section>

  <!-- Contact -->
  <section id="contacto" class="py-20 bg-gradient-to-br from-navy-dark via-navy to-navy-light text-white">
    <div class="max-w-3xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center mb-4">Pedí tu presupuesto</h2>
      <p class="text-blue-200 text-center mb-10">Contanos qué necesitás y te respondemos en menos de 24 horas.</p>
      <form class="grid md:grid-cols-2 gap-5">
        <input type="text" placeholder="Nombre / Empresa" class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-blue-300 focus:outline-none focus:border-accent transition">
        <input type="tel" placeholder="Teléfono" class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-blue-300 focus:outline-none focus:border-accent transition">
        <select class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-blue-300 focus:outline-none focus:border-accent transition md:col-span-2">
          <option value="">Servicio que necesitás</option>
          <option>Homologación vehicular</option>
          <option>Ensayos no destructivos</option>
          <option>Recipientes a presión</option>
          <option>Equipos biomédicos</option>
          <option>Repuestos e insumos</option>
          <option>Otro</option>
        </select>
        <textarea rows="3" placeholder="Describí brevemente tu consulta..." class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-blue-300 focus:outline-none focus:border-accent transition md:col-span-2"></textarea>
        <button type="submit" class="bg-accent hover:bg-accent-dark text-navy font-bold py-4 rounded-xl text-lg transition shadow-lg md:col-span-2">
          Enviar consulta
        </button>
      </form>
    </div>
  </section>

  <!-- Footer -->
  <footer class="bg-navy-dark text-blue-300 py-12">
    <div class="max-w-6xl mx-auto px-4 grid md:grid-cols-3 gap-8 text-sm">
      <div>
        <p class="text-white font-extrabold text-lg mb-3">INGENSA</p>
        <p class="leading-relaxed">Ingeniería & Ensayos<br>Olavarría, Buenos Aires, Argentina</p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Contacto</p>
        <p>📞 02284 50-2576</p>
        <p>✉️ info@ingensaolavarria.com.ar</p>
        <p>✉️ ensayos@ingensaolavarria.com.ar</p>
        <p>✉️ vehicular@ingensaolavarria.com.ar</p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Áreas</p>
        <p>Homologación · Ensayos · Presión · Biomédicos</p>
        <p class="mt-3 text-xs text-blue-400">© 2026 INGENSA. Todos los derechos reservados.</p>
      </div>
    </div>
  </footer>

  <!-- WhatsApp -->
  <a href="https://wa.me/5492284502576?text=Hola!%20Necesito%20consultar%20por%20un%20servicio" target="_blank" rel="noopener"
     class="fixed bottom-6 right-6 z-50 bg-green-500 hover:bg-green-600 text-white w-16 h-16 rounded-full flex items-center justify-center shadow-2xl transition-transform hover:scale-110">
    <svg class="w-8 h-8" fill="currentColor" viewBox="0 0 24 24"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>
  </a>

</body>
</html>"""


def main():
    out_dir = results_dir_for(BIZ_NAME)
    out_dir.mkdir(parents=True, exist_ok=True)

    issues = json.dumps(UX_ANALYSIS["issues"], ensure_ascii=False)
    recommendations = json.dumps(UX_ANALYSIS["recommendations"], ensure_ascii=False)

    with get_session() as session:
        biz = session.get(Business, BUSINESS_ID)
        existing_ux = session.execute(
            select(UxAnalysis).where(UxAnalysis.business_id == BUSINESS_ID)
        ).scalar_one_or_none()
        if existing_ux:
            existing_ux.issues = issues
            existing_ux.recommendations = recommendations
            existing_ux.v0_prompt = V0_PROMPT
        else:
            session.add(UxAnalysis(
                business_id=BUSINESS_ID, issues=issues,
                recommendations=recommendations, v0_prompt=V0_PROMPT,
            ))
        biz.status = BusinessStatus.analyzed
    print("✓ UX analysis stored")

    (out_dir / "report.md").write_text(REPORT_MD, encoding="utf-8")
    print(f"✓ Report written")

    html_path = out_dir / "index.html"
    html_path.write_text(LANDING_HTML, encoding="utf-8")
    print(f"✓ Landing saved")

    with get_session() as session:
        biz = session.get(Business, BUSINESS_ID)
        existing_lp = session.execute(
            select(LandingPage).where(LandingPage.business_id == BUSINESS_ID)
        ).scalar_one_or_none()
        if existing_lp:
            existing_lp.raw_html = LANDING_HTML
            existing_lp.deploy_path = str(html_path.resolve())
            existing_lp.deploy_url = f"file://{html_path.resolve()}"
        else:
            session.add(LandingPage(
                business_id=BUSINESS_ID, raw_html=LANDING_HTML,
                deploy_path=str(html_path.resolve()),
                deploy_url=f"file://{html_path.resolve()}",
            ))
        biz.status = BusinessStatus.generated
    print("✓ Landing page record in DB")

    async def screenshot():
        from playwright.async_api import async_playwright
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1280, "height": 800})
            await page.goto(f"file://{html_path.resolve()}", wait_until="networkidle")
            await page.screenshot(path=str(out_dir / "proposal.png"), full_page=True)
            await browser.close()
        print("✓ Proposal screenshot saved")

    asyncio.run(screenshot())

    print(f"\n--- Results for {BIZ_NAME} ---")
    for f in sorted(out_dir.iterdir()):
        print(f"  {f.name:20s} {f.stat().st_size / 1024:.0f} KB")
    print(f"\nOpen: file://{html_path.resolve()}")


if __name__ == "__main__":
    main()
