"""One-shot test: UX analysis + landing generation for business #2 (Ignisci Travel)."""

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import joinedload

SCREENSHOTS_DIR = Path(__file__).resolve().parent / "screenshots"

# --- UX Analysis (what Claude would produce) ---

UX_ANALYSIS = {
    "issues": [
        "Navigation menu is duplicated 4 times at the top of the page, creating confusion",
        "Multi-step form adds friction — users may drop off before completing all 4 steps",
        "No WhatsApp CTA despite Argentine audience heavily using WhatsApp for business",
        "No social proof: missing testimonials, reviews, or trust badges",
        "Page is extremely long with no sticky navigation — users lose context scrolling",
        "Package pricing lacks visual hierarchy — hard to compare options at a glance",
        "No urgency or scarcity signals on travel packages",
        "Contact email buried in footer, not prominent",
        "Mobile: hero section text may be too small, CTA buttons not thumb-friendly",
        "No clear value proposition above the fold — takes too long to understand the offer",
    ],
    "recommendations": [
        "Single clean navigation bar with sticky scroll behavior",
        "Add floating WhatsApp button linking to wa.me/5492915324324",
        "Simplify contact form to single step: name, phone, destination, submit",
        "Add customer testimonials section with star ratings",
        "Create visual package cards with clear price, duration, and CTA",
        "Add urgency badges: 'Últimos lugares' on select packages",
        "Mobile-first: larger touch targets, readable font sizes, simplified layout",
        "Hero section: strong headline + single CTA above the fold",
        "Add trust signals: years of experience, number of trips organized",
        "Sticky WhatsApp + phone contact bar on mobile",
    ],
}

V0_PROMPT = """Create a modern, conversion-focused single-page landing for an Argentine travel agency called "Ignisci Travel" based in Bahía Blanca, Argentina. Phone: 0291 15-532-4324. Email: contacto@igniscitravel.com.

Requirements:
- Single HTML file using Tailwind CSS CDN
- Mobile-first responsive design
- Color scheme: warm yellow (#F5A623) + dark navy (#1A2332) + white
- Hero section with headline "Tu próxima aventura empieza acá", subtext about personalized travel planning, and a prominent "Cotizá tu viaje" CTA button
- Trust bar: "13+ años de experiencia", "500+ viajes organizados", "Atención personalizada"
- Services section: trip planning, personalized service, 24/7 support
- Featured packages in card layout with prices, duration, destination, and "Ver más" buttons
- Simple contact form: name, phone, destination dropdown, message, submit
- Testimonials section with 3 reviews
- WhatsApp floating button linking to wa.me/5492915324324
- Footer with contact info, social links, address in Bahía Blanca
- All text in Argentine Spanish
- Clean, modern typography, plenty of whitespace"""

LANDING_HTML = """\
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Ignisci Travel — Tu próxima aventura empieza acá</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            brand: { DEFAULT: '#F5A623', dark: '#D4900E' },
            navy: { DEFAULT: '#1A2332', light: '#243044' }
          }
        }
      }
    }
  </script>
  <style>
    html { scroll-behavior: smooth }
    .hero-bg {
      background: linear-gradient(135deg, #1A2332 0%, #243044 50%, #1A2332 100%);
    }
  </style>
</head>
<body class="font-sans text-gray-800 antialiased">

  <!-- Navbar -->
  <nav class="fixed top-0 w-full bg-white/95 backdrop-blur shadow-sm z-50">
    <div class="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
      <a href="#" class="text-2xl font-bold text-navy">
        <span class="text-brand">I</span>GNISCI<span class="text-sm font-normal ml-1 text-gray-500">Travel</span>
      </a>
      <div class="hidden md:flex gap-6 text-sm font-medium text-gray-600">
        <a href="#servicios" class="hover:text-brand transition">Servicios</a>
        <a href="#paquetes" class="hover:text-brand transition">Paquetes</a>
        <a href="#testimonios" class="hover:text-brand transition">Testimonios</a>
        <a href="#contacto" class="hover:text-brand transition">Contacto</a>
      </div>
      <a href="#contacto"
         class="bg-brand hover:bg-brand-dark text-white px-5 py-2 rounded-full text-sm font-semibold transition shadow-md">
        Cotizá tu viaje
      </a>
    </div>
  </nav>

  <!-- Hero -->
  <section class="hero-bg pt-28 pb-20 md:pt-36 md:pb-28 text-white">
    <div class="max-w-6xl mx-auto px-4 text-center">
      <p class="text-brand font-semibold text-sm uppercase tracking-widest mb-4">Agencia de viajes en Bahía Blanca</p>
      <h1 class="text-4xl md:text-6xl font-extrabold leading-tight mb-6">
        Tu próxima aventura<br>empieza acá
      </h1>
      <p class="text-lg md:text-xl text-gray-300 max-w-2xl mx-auto mb-10">
        Planificamos tu viaje ideal con atención personalizada. Vos soñás, nosotros organizamos cada detalle.
      </p>
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <a href="#contacto"
           class="bg-brand hover:bg-brand-dark text-white px-8 py-4 rounded-full text-lg font-bold transition shadow-lg">
          Cotizá tu viaje gratis →
        </a>
        <a href="#paquetes"
           class="border-2 border-white/30 hover:border-white text-white px-8 py-4 rounded-full text-lg font-semibold transition">
          Ver paquetes
        </a>
      </div>
    </div>
  </section>

  <!-- Trust Bar -->
  <section class="bg-brand text-navy">
    <div class="max-w-6xl mx-auto px-4 py-6 grid grid-cols-1 md:grid-cols-3 gap-4 text-center">
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">13+</span>
        <span class="text-sm font-semibold text-left leading-tight">Años de<br>experiencia</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">500+</span>
        <span class="text-sm font-semibold text-left leading-tight">Viajes<br>organizados</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">100%</span>
        <span class="text-sm font-semibold text-left leading-tight">Atención<br>personalizada</span>
      </div>
    </div>
  </section>

  <!-- Services -->
  <section id="servicios" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-navy mb-4">¿Por qué elegirnos?</h2>
      <p class="text-gray-500 text-center max-w-xl mx-auto mb-14">
        Nos ocupamos de cada detalle para que vos solo te preocupes por disfrutar.
      </p>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="text-center p-8 rounded-2xl bg-gray-50 hover:shadow-lg transition">
          <div class="w-16 h-16 bg-brand/10 text-brand rounded-2xl flex items-center justify-center mx-auto mb-5 text-3xl">✈️</div>
          <h3 class="font-bold text-lg mb-3 text-navy">Planificación completa</h3>
          <p class="text-gray-500 text-sm leading-relaxed">
            Desde que nos contás tu destino ideal hasta tu regreso. Vuelos, alojamiento, excursiones y más.
          </p>
        </div>
        <div class="text-center p-8 rounded-2xl bg-gray-50 hover:shadow-lg transition">
          <div class="w-16 h-16 bg-brand/10 text-brand rounded-2xl flex items-center justify-center mx-auto mb-5 text-3xl">🎯</div>
          <h3 class="font-bold text-lg mb-3 text-navy">Viajes a medida</h3>
          <p class="text-gray-500 text-sm leading-relaxed">
            Cada viaje es único. Diseñamos propuestas personalizadas según tu presupuesto y preferencias.
          </p>
        </div>
        <div class="text-center p-8 rounded-2xl bg-gray-50 hover:shadow-lg transition">
          <div class="w-16 h-16 bg-brand/10 text-brand rounded-2xl flex items-center justify-center mx-auto mb-5 text-3xl">💬</div>
          <h3 class="font-bold text-lg mb-3 text-navy">Soporte continuo</h3>
          <p class="text-gray-500 text-sm leading-relaxed">
            Estamos disponibles antes, durante y después de tu viaje. Siempre al alcance por WhatsApp.
          </p>
        </div>
      </div>
    </div>
  </section>

  <!-- Packages -->
  <section id="paquetes" class="py-20 bg-gray-50">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-navy mb-4">Próximas salidas</h2>
      <p class="text-gray-500 text-center max-w-xl mx-auto mb-14">
        Paquetes con todo incluido listos para reservar. ¡No te los pierdas!
      </p>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition group">
          <div class="h-48 bg-gradient-to-br from-blue-400 to-indigo-600 flex items-end p-5">
            <span class="bg-red-500 text-white text-xs font-bold px-3 py-1 rounded-full">Últimos lugares</span>
          </div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-navy">Europa Mágica</h3>
            <p class="text-gray-400 text-sm mt-1">16 noches · Salida 7 de agosto</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-navy">USD 4.100</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">
                Ver más
              </a>
            </div>
          </div>
        </div>
        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition group">
          <div class="h-48 bg-gradient-to-br from-green-400 to-emerald-600 flex items-end p-5">
            <span class="bg-brand text-navy text-xs font-bold px-3 py-1 rounded-full">Popular</span>
          </div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-navy">Salta y Purmamarca</h3>
            <p class="text-gray-400 text-sm mt-1">5 noches · Salida 6 de agosto</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-navy">ARS 944.000</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">
                Ver más
              </a>
            </div>
          </div>
        </div>
        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition group">
          <div class="h-48 bg-gradient-to-br from-cyan-400 to-blue-500 flex items-end p-5"></div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-navy">Iguazú con Cataratas</h3>
            <p class="text-gray-400 text-sm mt-1">3 noches · Salida 14 de agosto</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-navy">ARS 550.000</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">
                Ver más
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- Testimonials -->
  <section id="testimonios" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-navy mb-14">Lo que dicen nuestros viajeros</h2>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "Viajamos a Europa con toda la familia y fue increíble. Se ocuparon de absolutamente todo. ¡Lo recomiendo al 100%!"
          </p>
          <p class="font-bold text-navy text-sm">María L.</p>
          <p class="text-gray-400 text-xs">Viaje a Europa · 2025</p>
        </div>
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "Excelente atención desde el primer mensaje. Nos armaron un viaje al Caribe a medida y fue un sueño."
          </p>
          <p class="font-bold text-navy text-sm">Carlos y Ana</p>
          <p class="text-gray-400 text-xs">Luna de miel · 2025</p>
        </div>
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "La mejor agencia de Bahía Blanca. Siempre responden rápido, te asesoran de verdad y los precios son muy competitivos."
          </p>
          <p class="font-bold text-navy text-sm">Roberto M.</p>
          <p class="text-gray-400 text-xs">Viajero frecuente</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Contact Form -->
  <section id="contacto" class="py-20 hero-bg text-white">
    <div class="max-w-3xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center mb-4">Cotizá tu viaje</h2>
      <p class="text-gray-400 text-center mb-10">
        Contanos a dónde querés ir y te armamos una propuesta a medida, sin compromiso.
      </p>
      <form class="grid md:grid-cols-2 gap-5">
        <input type="text" placeholder="Tu nombre"
               class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-gray-400 focus:outline-none focus:border-brand transition">
        <input type="tel" placeholder="Tu teléfono"
               class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-gray-400 focus:outline-none focus:border-brand transition">
        <select class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-gray-400 focus:outline-none focus:border-brand transition md:col-span-2">
          <option value="">¿A dónde querés ir?</option>
          <option>Caribe</option>
          <option>Europa</option>
          <option>Argentina</option>
          <option>Brasil</option>
          <option>Destino exótico</option>
          <option>Otro</option>
        </select>
        <textarea rows="3" placeholder="Contanos sobre tu viaje ideal..."
                  class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-gray-400 focus:outline-none focus:border-brand transition md:col-span-2"></textarea>
        <button type="submit"
                class="bg-brand hover:bg-brand-dark text-navy font-bold py-4 rounded-xl text-lg transition shadow-lg md:col-span-2">
          Enviar consulta
        </button>
      </form>
    </div>
  </section>

  <!-- Footer -->
  <footer class="bg-navy-light text-gray-400 py-12">
    <div class="max-w-6xl mx-auto px-4 grid md:grid-cols-3 gap-8 text-sm">
      <div>
        <p class="text-white font-bold text-lg mb-3"><span class="text-brand">I</span>GNISCI Travel</p>
        <p class="leading-relaxed">
          Agencia de viajes y turismo<br>
          Bahía Blanca, Buenos Aires, Argentina
        </p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Contacto</p>
        <p>📞 0291 15-532-4324</p>
        <p>✉️ contacto@igniscitravel.com</p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Seguinos</p>
        <p>Instagram · Facebook</p>
        <p class="mt-3 text-xs text-gray-500">© 2026 Ignisci Travel. Todos los derechos reservados.</p>
      </div>
    </div>
  </footer>

  <!-- WhatsApp Floating Button -->
  <a href="https://wa.me/5492915324324?text=Hola!%20Quiero%20info%20sobre%20paquetes%20de%20viaje"
     target="_blank" rel="noopener"
     class="fixed bottom-6 right-6 z-50 bg-green-500 hover:bg-green-600 text-white w-16 h-16 rounded-full flex items-center justify-center shadow-2xl transition-transform hover:scale-110"
     aria-label="Chat por WhatsApp">
    <svg class="w-8 h-8" fill="currentColor" viewBox="0 0 24 24">
      <path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/>
    </svg>
  </a>

</body>
</html>"""


def main():
    from autolanding.db.models import Business, BusinessStatus, UxAnalysis, LandingPage
    from autolanding.db.session import get_session

    business_id = 2
    place_id = "ChIJT70KVPm97ZUR10zQit1gZ7E"

    # --- Store UX Analysis ---
    issues = json.dumps(UX_ANALYSIS["issues"], ensure_ascii=False)
    recommendations = json.dumps(UX_ANALYSIS["recommendations"], ensure_ascii=False)

    with get_session() as session:
        biz = session.get(Business, business_id)
        existing_ux = session.execute(
            select(UxAnalysis).where(UxAnalysis.business_id == business_id)
        ).scalar_one_or_none()

        if existing_ux:
            existing_ux.issues = issues
            existing_ux.recommendations = recommendations
            existing_ux.v0_prompt = V0_PROMPT
        else:
            session.add(UxAnalysis(
                business_id=business_id,
                issues=issues,
                recommendations=recommendations,
                v0_prompt=V0_PROMPT,
            ))
        biz.status = BusinessStatus.analyzed
    print(f"✓ UX analysis stored for business #{business_id}")

    # --- Save landing HTML ---
    deploy_dir = Path("generated_landings") / place_id
    deploy_dir.mkdir(parents=True, exist_ok=True)
    html_path = deploy_dir / "index.html"
    html_path.write_text(LANDING_HTML, encoding="utf-8")
    print(f"✓ Landing HTML saved to {html_path}")

    # --- Store landing page record ---
    with get_session() as session:
        biz = session.get(Business, business_id)
        existing_lp = session.execute(
            select(LandingPage).where(LandingPage.business_id == business_id)
        ).scalar_one_or_none()

        if existing_lp:
            existing_lp.raw_html = LANDING_HTML
            existing_lp.deploy_path = str(html_path.resolve())
            existing_lp.deploy_url = f"file://{html_path.resolve()}"
        else:
            session.add(LandingPage(
                business_id=business_id,
                raw_html=LANDING_HTML,
                deploy_path=str(html_path.resolve()),
                deploy_url=f"file://{html_path.resolve()}",
            ))
        biz.status = BusinessStatus.generated
    print(f"✓ Landing page record stored in DB")

    # --- Screenshot the generated page ---
    async def take_screenshot():
        from playwright.async_api import async_playwright
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        out = SCREENSHOTS_DIR / f"{place_id}_generated.png"
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1280, "height": 800})
            await page.goto(f"file://{html_path.resolve()}", wait_until="networkidle")
            await page.screenshot(path=str(out), full_page=True)
            await browser.close()
        print(f"✓ Screenshot saved to {out}")

    asyncio.run(take_screenshot())

    # --- Summary ---
    with get_session() as session:
        biz = session.get(Business, business_id)
        print(f"\n--- Summary for {biz.name} ---")
        print(f"Status: {biz.status.value}")
        print(f"Email: {biz.email}")
        print(f"Open the landing: file://{html_path.resolve()}")


if __name__ == "__main__":
    main()
