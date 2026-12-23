// Smoke test proving each intended flaw is reachable.
const app = require("./server.js");
const srv = app.listen(3101, "127.0.0.1", async () => {
  const base = "http://127.0.0.1:3101";
  const j = (r) => r.json();
  let ok = true;
  const check = (name, cond) => { console.log((cond?"PASS":"FAIL")+" "+name); if(!cond) ok=false; };

  const admin = await fetch(base+"/admin").then(r=>r.text());
  check("open admin panel", admin.includes("Admin dashboard"));

  const order2 = await fetch(base+"/orders/2").then(j);
  check("IDOR reaches order 2", order2.item === "Secret admin order");

  const cart = await fetch(base+"/cart",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({productId:1,quantity:-5})}).then(j);
  check("negative quantity -> negative total", cart.total < 0);

  const coupons = Array(15).fill("SAVE10");
  const co = await fetch(base+"/checkout",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({productId:1,quantity:1,coupons})}).then(j);
  check("15x coupon collapses price", co.total < 60000*0.5);

  srv.close();
  process.exit(ok?0:1);
});
