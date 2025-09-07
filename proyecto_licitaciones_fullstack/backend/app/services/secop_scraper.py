# app/services/secop_scraper.py
from playwright.async_api import async_playwright

async def scrape_secop2(limit: int = 10):
    """
    Scrapea procesos en SECOP II (listado público).
    Devuelve los últimos procesos con campos principales.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # 🔹 Ajusta esta URL según el listado público de procesos
        await page.goto("https://community.secop.gov.co/STS/")

        # Esperamos a que cargue la lista
        await page.wait_for_selector(".card")

        # Extraemos los procesos
        procesos = await page.eval_on_selector_all(
            ".card",
            "(cards, limit) => cards.slice(0, limit).map(card => {"
            "  const numero = card.querySelector('.process-number')?.innerText || '';"
            "  const titulo = card.querySelector('.process-title')?.innerText || '';"
            "  const entidad = card.querySelector('.entity')?.innerText || '';"
            "  const objeto = card.querySelector('.object')?.innerText || '';"
            "  const modalidad = card.querySelector('.modality')?.innerText || '';"
            "  const estado = card.querySelector('.state')?.innerText || '';"
            "  const fecha = card.querySelector('.date')?.innerText || '';"
            "  const monto = card.querySelector('.amount')?.innerText || '';"
            "  return { numero, titulo, entidad, objeto, modalidad, estado, fecha_publicacion: fecha, monto_cop: monto };"
            "})",
            limit
        )

        await browser.close()
        return procesos

async def scrape_proceso_detalle(numero: str):
    """
    Scrapea el detalle de un proceso en SECOP II según el número.
    (Simulación: filtrar por número en la página principal y devolver datos).
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        await page.goto("https://community.secop.gov.co/STS/")

        # Buscar el proceso por número
        await page.fill("input[placeholder='Buscar']", numero)
        await page.keyboard.press("Enter")
        await page.wait_for_timeout(3000)

        detalle = await page.eval_on_selector(
            ".card",
            "(card) => {"
            "  if (!card) return null;"
            "  return {"
            "    numero: card.querySelector('.process-number')?.innerText || '',"
            "    titulo: card.querySelector('.process-title')?.innerText || '',"
            "    entidad: card.querySelector('.entity')?.innerText || '',"
            "    objeto: card.querySelector('.object')?.innerText || '',"
            "    modalidad: card.querySelector('.modality')?.innerText || '',"
            "    estado: card.querySelector('.state')?.innerText || '',"
            "    fecha_publicacion: card.querySelector('.date')?.innerText || '',"
            "    monto_cop: card.querySelector('.amount')?.innerText || ''"
            "  };"
            "}"
        )

        await browser.close()
        return detalle
