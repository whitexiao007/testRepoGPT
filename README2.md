# Webshare Proxy Integration

This adds residential proxies to avoid YouTube blocking cloud IPs.

## Proxies (from your account)
| Proxy Address   | Port | Username  | Password       | Country / City |
|-----------------|------|-----------|----------------|----------------|
| 23.95.150.145   | 6114 | gblgtnum  | bg541qljqpy5   | US / Buffalo   |
| 198.23.239.134  | 6540 | gblgtnum  | bg541qljqpy5   | US / Buffalo   |
| 45.38.107.97    | 6014 | gblgtnum  | bg541qljqpy5   | GB / London    |
| 207.244.217.165 | 6712 | gblgtnum  | bg541qljqpy5   | HR / Zagreb    |
| 107.172.163.27  | 6543 | gblgtnum  | bg541qljqpy5   | US / Bloomingdale |
| 104.222.161.211 | 6343 | gblgtnum  | bg541qljqpy5   | PL / Warsaw    |
| 64.137.96.74    | 6641 | gblgtnum  | bg541qljqpy5   | ES / Madrid    |
| 216.10.27.159   | 6837 | gblgtnum  | bg541qljqpy5   | US / Dallas    |
| 136.0.207.84    | 6661 | gblgtnum  | bg541qljqpy5   | US / Orem      |
| 142.147.128.93  | 6593 | gblgtnum  | bg541qljqpy5   | US / Ashburn   |

> **Security**: Do not commit credentials to public repos. Use `.env` or your platform's secret manager.

## Environment variables (.env)
Choose **one** approach:

### A) Single proxy
```
WEBPROXY_HOST=23.95.150.145
WEBPROXY_PORT=6114
WEBPROXY_USER=gblgtnum
WEBPROXY_PASS=bg541qljqpy5
```

### B) Rotation list (comma-separated host:port)
```
WEBPROXY_USERNAME=gblgtnum
WEBPROXY_PASSWORD=bg541qljqpy5
WEBPROXY_ROTATION=23.95.150.145:6114,198.23.239.134:6540,45.38.107.97:6014,207.244.217.165:6712,107.172.163.27:6543,104.222.161.211:6343,64.137.96.74:6641,216.10.27.159:6837,136.0.207.84:6661,142.147.128.93:6593
```

Optional API key to protect your endpoint:
```
API_KEY=replace-with-a-strong-random-string
```

## How it works
- If `WEBPROXY_HOST` is set, the server uses that single proxy.
- Else if `WEBPROXY_ROTATION` is set, the server iterates proxies until one succeeds.
- If neither is set, requests go direct (no proxy).

## Notes
- Some proxies will be slower or blocked intermittently—rotation helps.
- Keep the list fresh; replace blocked/slow IPs.
- You can log which proxy was used for observability.
