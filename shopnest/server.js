/*
 * ShopNest — an INTENTIONALLY VULNERABLE Express shop for learning, localhost only.
 *
 * Built to practise Ethical Hacking tasks 25-27: broken access control (open
 * admin panel), IDOR (view another user's order), and business-logic flaws
 * (negative quantity, unlimited coupon reuse). Deliberately insecure. Never
 * deploy it or expose it past 127.0.0.1. Same idea as DVWA / OWASP Juice Shop.
 *
 * Run:  npm install && npm start
 * Open: http://127.0.0.1:3000
 */
const express = require("express");
const app = express();
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// In-memory data. No real users or payments.
const USERS = []; // {id, name, role}
const ORDERS = [
  { id: 1, owner: 1, item: "Keyboard", total: 1500 },
  { id: 2, owner: 2, item: "Secret admin order", total: 99999 },
];
const PRODUCTS = [
  { id: 1, name: "Laptop", price: 60000 },
  { id: 2, name: "Mouse", price: 500 },
];
let nextUserId = 1;

const banner =
  '<p style="background:#fff3cd;border:1px solid #e0b000;padding:.5rem">' +
  "⚠ Intentionally vulnerable teaching lab. Localhost only.</p>";

app.get("/", (_req, res) => {
  res.send(`${banner}<h1>ShopNest</h1>
    <p>Practice targets:</p>
    <ul>
      <li>POST /register {name} then /admin — <b>broken access control</b> (task 25)</li>
      <li>GET /orders/:id — <b>IDOR</b>, try 1 then 2 (task 26)</li>
      <li>POST /cart {productId, quantity} — <b>negative quantity</b> (task 27)</li>
      <li>POST /checkout {productId, quantity, coupons:[..]} — <b>coupon reuse</b> (task 27)</li>
    </ul>`);
});

// --- Task 25: register + BROKEN ACCESS CONTROL --------------------------------
app.post("/register", (req, res) => {
  const user = { id: nextUserId++, name: req.body.name || "user", role: "user" };
  USERS.push(user);
  res.json({ message: "registered", user });
});

// VULNERABLE: no check that the caller is actually an admin.
app.get("/admin", (_req, res) => {
  res.send(`${banner}<h1>Admin dashboard</h1>
    <p>You reached the admin panel without being an admin.</p>
    <pre>${JSON.stringify(USERS, null, 2)}</pre>`);
});

// --- Task 26: IDOR ------------------------------------------------------------
// VULNERABLE: returns any order by id, never checks it belongs to the caller.
app.get("/orders/:id", (req, res) => {
  const order = ORDERS.find((o) => o.id === Number(req.params.id));
  if (!order) return res.status(404).json({ error: "no such order" });
  res.json(order); // should verify order.owner === currentUser.id
});

// --- Task 27: business logic --------------------------------------------------
// VULNERABLE: trusts the quantity, so a negative number makes the total negative.
app.post("/cart", (req, res) => {
  const product = PRODUCTS.find((p) => p.id === Number(req.body.productId));
  if (!product) return res.status(404).json({ error: "no such product" });
  const quantity = Number(req.body.quantity); // not validated as > 0
  res.json({ item: product.name, quantity, total: product.price * quantity });
});

// VULNERABLE: applies every coupon in the list, so the same one 15 times stacks.
app.post("/checkout", (req, res) => {
  const product = PRODUCTS.find((p) => p.id === Number(req.body.productId));
  if (!product) return res.status(404).json({ error: "no such product" });
  const quantity = Number(req.body.quantity) || 1;
  let total = product.price * quantity;
  const coupons = Array.isArray(req.body.coupons) ? req.body.coupons : [];
  for (const c of coupons) {
    if (c === "SAVE10") total = total * 0.9; // no "once per order" check
  }
  res.json({ item: product.name, quantity, couponsApplied: coupons.length, total });
});

if (require.main === module) {
  app.listen(3000, "127.0.0.1", () =>
    console.log("ShopNest (vulnerable lab) on http://127.0.0.1:3000")
  );
}
module.exports = app;
