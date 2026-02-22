# Promocoes Livelo

Bot que coleta promoções de pontos da Livelo e manda pro n8n.

## Rodar local

```bash
pip install -r requirements.txt
playwright install chromium
```

Criar um `.env`:
```
N8N_WEBHOOK_URL=sua_url
```

Executar:
```bash
pytest main.py::test_buscar_promocoes_livelo -v -s
```

## Automação

Roda todo dia 09h via GitHub Actions.

## n8n

Tem um template em `n8n/template.json` que:
- Pega os dados do webhook
- Organiza as promoções
- Manda pro Google Sheets, para no futuro ter analise e entender se existe padrao nas campanhas.

Só importar no n8n.
