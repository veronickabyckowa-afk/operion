"""Send one inventory digest to an explicitly configured Telegram chat.
Use --dry-run to inspect the message without sending anything.
"""
import argparse, os
import httpx

def build_message(products):
    low=[p for p in products if p['stock']<p['minimum']]
    return 'Operion · Stock alert\n'+('\n'.join(f"{p['sku']} {p['name']}: {p['stock']} / {p['minimum']}" for p in low) or 'No shortages')

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--base-url',default='http://127.0.0.1:8000'); parser.add_argument('--dry-run',action='store_true'); args=parser.parse_args()
    with httpx.Client(base_url=args.base_url,timeout=10,headers={'X-Operion-Request':'1'}) as client:
        login=client.post('/api/auth/login',json={'username':os.getenv('OPERION_USERNAME','demo'),'password':os.getenv('OPERION_PASSWORD','operion-demo')})
        login.raise_for_status()
        res=client.get('/api/products'); res.raise_for_status(); message=build_message(res.json())
    if args.dry_run: print(message); return
    token=os.getenv('TELEGRAM_BOT_TOKEN'); chat=os.getenv('TELEGRAM_CHAT_ID')
    if not token or not chat: parser.error('Configure TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID or use --dry-run')
    try:
        res=httpx.post(f'https://api.telegram.org/bot{token}/sendMessage',json={'chat_id':chat,'text':message},timeout=10)
        if not res.is_success or not res.json().get('ok'): raise RuntimeError('Telegram rejected the message')
    except httpx.HTTPError: raise SystemExit('Telegram connection failed') from None
    print('Digest sent.')
if __name__=='__main__': main()
