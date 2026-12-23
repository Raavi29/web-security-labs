# ShopNest (intentionally vulnerable — localhost only)

A tiny Express shop for practising Ethical Hacking tasks 25–27. Deliberately
insecure. Never deploy it or expose it past 127.0.0.1.

## Run
```
npm install
npm start      # http://127.0.0.1:3000
```

## What to try (use Burp Repeater or curl)
- **Broken access control (25):** `GET /admin` with no login lets you in.
- **IDOR (26):** `GET /orders/1` is yours; `GET /orders/2` is someone else's.
- **Negative quantity (27):** `POST /cart {"productId":1,"quantity":-5}` → negative total.
- **Coupon reuse (27):** `POST /checkout {"productId":1,"quantity":1,"coupons":["SAVE10","SAVE10",...]}` → price collapses.

## How each would be fixed
- Access control: check the session role before serving `/admin`.
- IDOR: verify `order.owner === currentUser.id`.
- Business logic: reject quantity ≤ 0; allow a coupon once per order and recompute server-side.
