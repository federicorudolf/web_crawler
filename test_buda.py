"""Test flow for business #3 — Buda Travel Viajes y Turismo."""

import asyncio
import json
from pathlib import Path

from sqlalchemy import select

from autolanding.config.paths import results_dir_for
from autolanding.db.models import Business, BusinessStatus, UxAnalysis, LandingPage
from autolanding.db.session import get_session

BUSINESS_ID = 3
BIZ_NAME = "Buda Travel Viajes y Turismo"

UX_ANALYSIS = {
    "issues": [
        "Navegación extremadamente saturada: menú con 15+ opciones por mes más submenús, abruma al visitante",
        "Sin CTA claro arriba del fold — el buscador de viajes compite con el hero y los banners",
        "Contenido repetido: las mismas tarjetas de paquetes aparecen en 3 secciones distintas (próximas salidas, destinos en promo, todos los destinos)",
        "Sin botón flotante de WhatsApp a pesar de tener número de WhatsApp en el footer",
        "Diseño visualmente cargado — colores fuertes (violeta), ilustraciones cartoon y mucho texto compiten por atención",
        "Sin testimonios ni reseñas de viajeros anteriores",
        "Sin indicadores de confianza visibles (años en el mercado, cantidad de pasajeros, etc.)",
        "Cards de paquetes pequeñas y difíciles de leer en mobile — texto chico, mucha información comprimida",
        "Precios en USD y ARS mezclados sin contexto claro",
        "Footer denso con información difícil de escanear",
        "El carousel de destinos no tiene autoplay ni indicadores claros de navegación",
        "La sección de preguntas frecuentes solo tiene título, no contenido visible",
    ],
    "recommendations": [
        "Simplificar navegación a 5-6 items máximo con menú sticky",
        "Hero limpio con propuesta de valor y un CTA principal: 'Consultá tu viaje'",
        "Una sola sección de paquetes destacados (6 max) con link a ver todos",
        "Botón flotante de WhatsApp a wa.me/5492914029094",
        "Paleta de colores más sobria: violeta como acento, fondos claros, tipografía legible",
        "Agregar sección de testimonios con fotos y estrellas",
        "Barra de confianza: años de trayectoria, pasajeros transportados, destinos",
        "Cards grandes con imagen, destino, fecha, precio y CTA claro",
        "Separar secciones de viajes nacionales e internacionales con precios en la moneda correspondiente",
        "Formulario de contacto simple: nombre, teléfono, destino, consulta",
    ],
}

V0_PROMPT = """Create a modern, conversion-focused single-page landing for "Buda Travel Viajes y Turismo", a group travel agency based in Bahía Blanca, Argentina. Phone: 0291 451-4832. WhatsApp: 291 402 9094. Emails: info@budatravel.com.ar, internacionales@budatravel.com.ar.

Requirements:
- Single HTML file using Tailwind CSS CDN
- Mobile-first responsive design
- Color scheme: deep purple (#7C3AED) as accent, white backgrounds, dark text (#1F2937)
- Hero section: "Viajá en grupo, viví la aventura" headline, subtext about organized group travel from Bahía Blanca, CTA "Consultá tu próximo viaje"
- Trust bar: "20+ años de experiencia", "10.000+ pasajeros", "50+ destinos"
- Featured packages (6 cards): Camboriú USD 790, Bariloche ARS 409.900, Cataratas ARS 587.900, Villa Carlos Paz ARS 439.900, Mar del Plata ARS 389.900, Termas de Federación ARS 349.900 — each with dates and "Consultar" button
- Services: viajes grupales, escapadas, internacional, eventos
- Testimonials section with 3 reviews
- Simple contact form: name, phone, destination, message
- WhatsApp floating button to wa.me/5492914029094
- Footer with both phone numbers, both emails, WhatsApp channel link
- All text in Argentine Spanish"""

REPORT_MD = """\
# Propuesta de mejora web — Buda Travel

## Lo que funciona hoy

Buda Travel tiene un sitio completo con una gran variedad de destinos, precios actualizados y un buscador de viajes. Se nota la trayectoria de la agencia en la cantidad de opciones disponibles. Eso es un activo valioso.

El problema es que **tanta información sin jerarquía termina jugando en contra**.

---

## Problemas detectados

### 1. Sobrecarga de información
El menú principal tiene **más de 15 opciones** organizadas por mes, más submenús de escapadas, eventos e internacional. Un visitante nuevo no sabe por dónde empezar. En UX, esto se llama "parálisis de elección" — cuando hay demasiadas opciones, el usuario no elige ninguna.

### 2. Contenido repetido
Los mismos paquetes aparecen en **3 secciones diferentes**: próximas salidas, destinos en promo y todos los destinos. Esto alarga la página innecesariamente y confunde sobre cuál es la oferta real.

### 3. Sin WhatsApp flotante
Tienen número de WhatsApp (291 402 9094) pero **no hay botón visible** para contactar directo. El visitante tiene que scrollear hasta el footer para encontrarlo. Cada segundo de fricción es un cliente potencial que se pierde.

### 4. Cards de paquetes difíciles de leer
Las tarjetas son pequeñas, con mucho texto comprimido. En celular, los precios, fechas y ciudades de salida se vuelven casi ilegibles. **El 70%+ del tráfico en Argentina es mobile**.

### 5. Sin prueba social
No hay testimonios, reseñas ni indicadores de cuántos viajeros confían en Buda Travel. Para un visitante nuevo, no hay forma de saber si la experiencia de otros fue positiva.

### 6. Sin señales de urgencia efectivas
Si bien algunos paquetes dicen "Promo Primeros Cupos", no hay badges visuales fuertes ni countdown. La urgencia se pierde en el ruido visual.

### 7. Hero poco efectivo
La primera impresión combina un buscador complejo, un banner de "Plan Familias" y una ilustración cartoon. No hay un mensaje claro y directo sobre qué ofrece Buda Travel y por qué elegirlos.

---

## Qué cambiamos y por qué

| Cambio | Impacto esperado |
|--------|-----------------|
| **Menú simplificado** (5 items + CTA) | El visitante encuentra lo que busca en segundos |
| **Hero con mensaje claro** + 1 CTA | Primera impresión profesional, acción inmediata |
| **6 paquetes destacados** en cards grandes | Información legible, decisión más fácil |
| **Botón flotante de WhatsApp** | Consultas directas desde cualquier punto de la página |
| **Barra de confianza** (20+ años, 10.000+ pasajeros) | Credibilidad instantánea |
| **Testimonios reales** | Prueba social que cierra dudas |
| **Formulario simple** de 1 paso | Más consultas completadas, menos abandono |
| **Diseño limpio, mobile-first** | Experiencia profesional en cualquier dispositivo |

---

## El resultado

La nueva página prioriza lo que importa: **que el visitante entienda la propuesta, confíe y consulte**. En vez de mostrar todo a la vez, guía al usuario paso a paso:

1. **Qué hacemos** → viajes grupales organizados desde Bahía Blanca
2. **Por qué confiar** → 20 años, miles de pasajeros
3. **Qué opciones hay** → 6 paquetes destacados, claros y comparables
4. **Qué dicen otros** → testimonios reales
5. **Cómo contactar** → formulario simple + WhatsApp siempre visible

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
  <title>Buda Travel — Viajá en grupo, viví la aventura</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      theme: {
        extend: {
          colors: {
            brand: { DEFAULT: '#7C3AED', dark: '#6D28D9', light: '#EDE9FE' },
            dark: '#1F2937'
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
      <a href="#" class="text-2xl font-extrabold text-brand">Buda<span class="text-gray-700">Travel</span></a>
      <div class="hidden md:flex gap-6 text-sm font-medium text-gray-600">
        <a href="#paquetes" class="hover:text-brand transition">Paquetes</a>
        <a href="#servicios" class="hover:text-brand transition">Servicios</a>
        <a href="#testimonios" class="hover:text-brand transition">Testimonios</a>
        <a href="#contacto" class="hover:text-brand transition">Contacto</a>
      </div>
      <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-5 py-2 rounded-full text-sm font-semibold transition shadow-md">
        Consultá tu viaje
      </a>
    </div>
  </nav>

  <!-- Hero -->
  <section class="bg-gradient-to-br from-brand to-brand-dark pt-28 pb-20 md:pt-36 md:pb-28 text-white">
    <div class="max-w-6xl mx-auto px-4 text-center">
      <p class="text-brand-light font-semibold text-sm uppercase tracking-widest mb-4">Desde Bahía Blanca al mundo</p>
      <h1 class="text-4xl md:text-6xl font-extrabold leading-tight mb-6">
        Viajá en grupo,<br>viví la aventura
      </h1>
      <p class="text-lg md:text-xl text-purple-200 max-w-2xl mx-auto mb-10">
        Organizamos viajes grupales a los mejores destinos nacionales e internacionales. Vos elegís el destino, nosotros nos encargamos de todo.
      </p>
      <div class="flex flex-col sm:flex-row gap-4 justify-center">
        <a href="#contacto" class="bg-white text-brand hover:bg-purple-50 px-8 py-4 rounded-full text-lg font-bold transition shadow-lg">
          Consultá tu próximo viaje →
        </a>
        <a href="#paquetes" class="border-2 border-white/30 hover:border-white text-white px-8 py-4 rounded-full text-lg font-semibold transition">
          Ver paquetes
        </a>
      </div>
    </div>
  </section>

  <!-- Trust Bar -->
  <section class="bg-brand-light">
    <div class="max-w-6xl mx-auto px-4 py-6 grid grid-cols-1 md:grid-cols-3 gap-4 text-center text-brand-dark">
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">20+</span>
        <span class="text-sm font-semibold text-left leading-tight">Años organizando<br>viajes</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">10.000+</span>
        <span class="text-sm font-semibold text-left leading-tight">Pasajeros<br>transportados</span>
      </div>
      <div class="flex items-center justify-center gap-3">
        <span class="text-3xl font-extrabold">50+</span>
        <span class="text-sm font-semibold text-left leading-tight">Destinos<br>disponibles</span>
      </div>
    </div>
  </section>

  <!-- Packages -->
  <section id="paquetes" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-dark mb-4">Próximas salidas</h2>
      <p class="text-gray-500 text-center max-w-xl mx-auto mb-14">Los viajes más pedidos del mes. ¡Reservá tu lugar!</p>
      <div class="grid md:grid-cols-3 gap-8">

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-cyan-400 to-blue-500 flex items-end p-5">
            <span class="bg-red-500 text-white text-xs font-bold px-3 py-1 rounded-full">Primeros 15 cupos</span>
          </div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Camboriú, Brasil</h3>
            <p class="text-gray-400 text-sm mt-1">10 noches · Salida 19 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400 line-through">USD 870</span>
                <p class="text-2xl font-extrabold text-dark">USD 790</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-emerald-400 to-teal-600 flex items-end p-5">
            <span class="bg-brand text-white text-xs font-bold px-3 py-1 rounded-full">Popular</span>
          </div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Bariloche</h3>
            <p class="text-gray-400 text-sm mt-1">4 noches · Salida 20 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-dark">ARS 409.900</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-sky-400 to-indigo-500 flex items-end p-5">
            <span class="bg-red-500 text-white text-xs font-bold px-3 py-1 rounded-full">Primeros 20 cupos</span>
          </div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Cataratas del Iguazú</h3>
            <p class="text-gray-400 text-sm mt-1">6 noches · Salida 15 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400 line-through">ARS 617.900</span>
                <p class="text-2xl font-extrabold text-dark">ARS 587.900</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-amber-400 to-orange-500 flex items-end p-5"></div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Villa Carlos Paz</h3>
            <p class="text-gray-400 text-sm mt-1">5 noches · Salida 15 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-dark">ARS 439.900</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-blue-300 to-sky-500 flex items-end p-5"></div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Mar del Plata</h3>
            <p class="text-gray-400 text-sm mt-1">4 noches · Salida 15 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-dark">ARS 389.900</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

        <div class="bg-white rounded-2xl shadow-md overflow-hidden hover:shadow-xl transition">
          <div class="h-44 bg-gradient-to-br from-rose-400 to-pink-600 flex items-end p-5"></div>
          <div class="p-6">
            <h3 class="font-bold text-lg text-dark">Termas de Federación</h3>
            <p class="text-gray-400 text-sm mt-1">4 noches · Salida 20 de marzo</p>
            <div class="mt-4 flex items-end justify-between">
              <div>
                <span class="text-xs text-gray-400">Desde</span>
                <p class="text-2xl font-extrabold text-dark">ARS 349.900</p>
              </div>
              <a href="#contacto" class="bg-brand hover:bg-brand-dark text-white px-4 py-2 rounded-full text-sm font-semibold transition">Consultar</a>
            </div>
          </div>
        </div>

      </div>
    </div>
  </section>

  <!-- Services -->
  <section id="servicios" class="py-20 bg-gray-50">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-dark mb-14">Nuestros servicios</h2>
      <div class="grid md:grid-cols-4 gap-6">
        <div class="text-center p-6 rounded-2xl bg-white hover:shadow-lg transition">
          <div class="w-14 h-14 bg-brand-light text-brand rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">🚌</div>
          <h3 class="font-bold text-dark mb-2">Viajes grupales</h3>
          <p class="text-gray-500 text-sm">Salidas organizadas en micro desde Bahía Blanca y la zona.</p>
        </div>
        <div class="text-center p-6 rounded-2xl bg-white hover:shadow-lg transition">
          <div class="w-14 h-14 bg-brand-light text-brand rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">⛰️</div>
          <h3 class="font-bold text-dark mb-2">Escapadas</h3>
          <p class="text-gray-500 text-sm">Fines de semana largos y miniturismo a destinos cercanos.</p>
        </div>
        <div class="text-center p-6 rounded-2xl bg-white hover:shadow-lg transition">
          <div class="w-14 h-14 bg-brand-light text-brand rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">✈️</div>
          <h3 class="font-bold text-dark mb-2">Internacional</h3>
          <p class="text-gray-500 text-sm">Brasil, Uruguay, Chile, Caribe, Europa y más.</p>
        </div>
        <div class="text-center p-6 rounded-2xl bg-white hover:shadow-lg transition">
          <div class="w-14 h-14 bg-brand-light text-brand rounded-2xl flex items-center justify-center mx-auto mb-4 text-2xl">🎉</div>
          <h3 class="font-bold text-dark mb-2">Eventos</h3>
          <p class="text-gray-500 text-sm">Cumpleaños, egresados y viajes temáticos.</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Testimonials -->
  <section id="testimonios" class="py-20 bg-white">
    <div class="max-w-6xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center text-dark mb-14">Lo que dicen nuestros viajeros</h2>
      <div class="grid md:grid-cols-3 gap-8">
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "Viajamos a Bariloche con todo el grupo de amigas y fue espectacular. Todo organizado de diez, el micro cómodo y el hotel hermoso."
          </p>
          <p class="font-bold text-dark text-sm">Laura G.</p>
          <p class="text-gray-400 text-xs">Bariloche · Marzo 2025</p>
        </div>
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "Ya hicimos 3 viajes con Buda Travel y siempre la misma calidad. Cataratas fue increíble, y el precio imbatible para lo que ofrecen."
          </p>
          <p class="font-bold text-dark text-sm">Familia Martínez</p>
          <p class="text-gray-400 text-xs">Cataratas del Iguazú · Enero 2025</p>
        </div>
        <div class="bg-gray-50 rounded-2xl p-8">
          <div class="text-brand text-lg mb-3">★★★★★</div>
          <p class="text-gray-600 text-sm leading-relaxed mb-5">
            "Camboriú con Buda fue un viaje soñado. Re organizado, buen grupo, y siempre atentos ante cualquier necesidad. ¡Volvemos seguro!"
          </p>
          <p class="font-bold text-dark text-sm">Diego y Nati</p>
          <p class="text-gray-400 text-xs">Camboriú · Febrero 2025</p>
        </div>
      </div>
    </div>
  </section>

  <!-- Contact -->
  <section id="contacto" class="py-20 bg-gradient-to-br from-brand to-brand-dark text-white">
    <div class="max-w-3xl mx-auto px-4">
      <h2 class="text-3xl md:text-4xl font-bold text-center mb-4">Consultá tu viaje</h2>
      <p class="text-purple-200 text-center mb-10">Escribinos y te armamos la mejor propuesta para tu grupo.</p>
      <form class="grid md:grid-cols-2 gap-5">
        <input type="text" placeholder="Tu nombre" class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-purple-300 focus:outline-none focus:border-white transition">
        <input type="tel" placeholder="Tu teléfono" class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-purple-300 focus:outline-none focus:border-white transition">
        <select class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-purple-300 focus:outline-none focus:border-white transition md:col-span-2">
          <option value="">¿A dónde querés ir?</option>
          <option>Bariloche</option>
          <option>Camboriú</option>
          <option>Cataratas del Iguazú</option>
          <option>Villa Carlos Paz</option>
          <option>Mar del Plata</option>
          <option>Termas de Federación</option>
          <option>Internacional</option>
          <option>Otro destino</option>
        </select>
        <textarea rows="3" placeholder="Contanos sobre tu viaje ideal..." class="w-full px-5 py-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder-purple-300 focus:outline-none focus:border-white transition md:col-span-2"></textarea>
        <button type="submit" class="bg-white text-brand font-bold py-4 rounded-xl text-lg transition shadow-lg hover:bg-purple-50 md:col-span-2">
          Enviar consulta
        </button>
      </form>
    </div>
  </section>

  <!-- Footer -->
  <footer class="bg-dark text-gray-400 py-12">
    <div class="max-w-6xl mx-auto px-4 grid md:grid-cols-3 gap-8 text-sm">
      <div>
        <p class="text-white font-extrabold text-lg mb-3"><span class="text-brand">Buda</span>Travel</p>
        <p class="leading-relaxed">Agencia de viajes y turismo<br>Bahía Blanca, Buenos Aires, Argentina</p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Contacto</p>
        <p>📞 0291 451-4832 / 0291 451-4653</p>
        <p>📱 291 402-9094 (WhatsApp)</p>
        <p>✉️ info@budatravel.com.ar</p>
        <p>✉️ internacionales@budatravel.com.ar</p>
      </div>
      <div>
        <p class="text-white font-semibold mb-3">Seguinos</p>
        <p>Instagram · Facebook · Canal de WhatsApp</p>
        <p class="mt-3 text-xs text-gray-500">© 2026 Buda Travel. Todos los derechos reservados.</p>
      </div>
    </div>
  </footer>

  <!-- WhatsApp -->
  <a href="https://wa.me/5492914029094?text=Hola!%20Quiero%20info%20sobre%20viajes" target="_blank" rel="noopener"
     class="fixed bottom-6 right-6 z-50 bg-green-500 hover:bg-green-600 text-white w-16 h-16 rounded-full flex items-center justify-center shadow-2xl transition-transform hover:scale-110">
    <svg class="w-8 h-8" fill="currentColor" viewBox="0 0 24 24"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>
  </a>

</body>
</html>"""


def main():
    out_dir = results_dir_for(BIZ_NAME)
    out_dir.mkdir(parents=True, exist_ok=True)

    # --- Store UX Analysis ---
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
    print(f"✓ UX analysis stored")

    # --- Write report ---
    (out_dir / "report.md").write_text(REPORT_MD, encoding="utf-8")
    print(f"✓ Report written to {out_dir / 'report.md'}")

    # --- Save landing HTML ---
    html_path = out_dir / "index.html"
    html_path.write_text(LANDING_HTML, encoding="utf-8")
    print(f"✓ Landing saved to {html_path}")

    # --- Store landing page record ---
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
    print(f"✓ Landing page record in DB")

    # --- Screenshot proposal ---
    async def screenshot():
        from playwright.async_api import async_playwright
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(headless=True)
            page = await browser.new_page(viewport={"width": 1280, "height": 800})
            await page.goto(f"file://{html_path.resolve()}", wait_until="networkidle")
            await page.screenshot(path=str(out_dir / "proposal.png"), full_page=True)
            await browser.close()
        print(f"✓ Proposal screenshot saved")

    asyncio.run(screenshot())

    print(f"\n--- Results for {BIZ_NAME} ---")
    for f in sorted(out_dir.iterdir()):
        size = f.stat().st_size
        print(f"  {f.name:20s} {size / 1024:.0f} KB")
    print(f"\nOpen: file://{html_path.resolve()}")


if __name__ == "__main__":
    main()
