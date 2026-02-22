import os
import requests
import re
from playwright.sync_api import Page
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

TIMEOUT_PAGE_LOAD = 5000
TIMEOUT_SCROLL = 3000

def enviar_webhook(data):
    url = os.getenv("N8N_WEBHOOK_URL")
    if not url:
        return False
    
    payload = {
        "timestamp": datetime.now().isoformat(),
        "total": len(data),
        "fonte": "Livelo", 
        "promocoes": data
    }
    
    try:
        resp = requests.post(url, json=payload, timeout=30)
        if resp.status_code == 200:
            print(f"Enviado: {len(data)} promocoes")
            return True
        return False
    except Exception as e:
        print(f"Erro webhook: {e}")
        return False

def extrair_pontos(texto):
    nums = re.findall(r'\d+', texto)
    if not nums:
        return 0
    # pega o maior se tiver "ate" no texto
    if "até" in texto.lower():
        return max(int(n) for n in nums)
    return int(nums[0])

def test_buscar_promocoes_livelo(page: Page):
    page.goto("https://www.livelo.com.br/juntar-pontos/todos-os-parceiros")
    page.wait_for_timeout(TIMEOUT_PAGE_LOAD)
    
    # scroll pra carregar lazy loading
    page.wait_for_timeout(TIMEOUT_SCROLL)
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(2000)
    
    # tenta varios seletores pq a livelo muda o DOM
    selectors = [
        '[data-testid="div_PartnerCard"]',
        '[class*="PartnerCard"]',
        '[class*="partner-card"]', 
        '.partner-item',
        '[data-testid*="Partner"]',
        '[data-testid*="Card"]'
    ]
    
    cards = None
    for sel in selectors:
        try:
            page.wait_for_selector(sel, timeout=5000)
            cards = page.locator(sel)
            if cards.count() > 0:
                break
        except:
            pass
    
    # se nao achou, tenta reload
    if not cards or cards.count() == 0:
        page.wait_for_timeout(3000)
        page.reload()
        page.wait_for_timeout(5000)
        
        for sel in selectors:
            try:
                page.wait_for_selector(sel, timeout=3000)
                cards = page.locator(sel)
                if cards.count() > 0:
                    break
            except:
                pass
        
        if not cards or cards.count() == 0:
            enviar_webhook([{"erro": "Cards nao encontrados"}])
            return
    
    total = cards.count()
    print(f"{total} cards encontrados")
    
    promos = []
    
    for i in range(total):
        try:
            card = cards.nth(i)
            parceiro = "Desconhecido"
            
            # tenta pegar nome da imagem alt
            img = card.locator('img')
            if img.count() > 0:
                alt = img.first.get_attribute("alt")
                if alt:
                    parceiro = alt.replace("Logo ", "").replace("logo ", "").strip()
            
            # se nao achou, pega qualquer texto
            if parceiro == "Desconhecido":
                texts = card.locator('text=').all()
                for t in texts:
                    txt = t.inner_text().strip()
                    if txt and len(txt) > 2 and not txt.isdigit():
                        parceiro = txt
                        break
            
            # extrai info de pontos
            pontos = "N/A"
            patterns = [
                '[data-testid*="Parity"]',
                '[data-testid*="Point"]', 
                '*[text*="pontos"]',
                '*[text*="ponto"]',
                '*[text*="R$"]'
            ]
            
            for p in patterns:
                try:
                    elem = card.locator(p).first
                    if elem.count() > 0:
                        pontos = elem.inner_text().strip()
                        if pontos:
                            break
                except:
                    pass
            
            # fallback: procura em todo texto do card  
            if pontos == "N/A":
                texto = card.inner_text()
                for linha in texto.split('\n'):
                    if any(c.isdigit() for c in linha) and ('ponto' in linha.lower() or 'r$' in linha.lower()):
                        pontos = linha.strip()
                        break
            
            if parceiro != "Desconhecido":
                pontos_txt = pontos.replace('\n', ' ').strip()
                pontos_num = extrair_pontos(pontos_txt)
                
                promos.append({
                    "parceiro": parceiro,
                    "pontos_texto": pontos_txt,
                    "pontos_numericos": pontos_num,
                    "moeda": "R$" if "R$" in pontos_txt else "U$" if "U$" in pontos_txt else "R$"
                })
                
        except:
            pass
    
    if promos:
        # ordena por pontos (maior primeiro)
        promos = sorted(promos, key=lambda x: x['pontos_numericos'], reverse=True)
        enviar_webhook(promos)
        print(f"{len(promos)} promocoes enviadas")
    else:
        enviar_webhook([{"erro": "Nenhuma promocao encontrada"}])