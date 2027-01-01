# The sixteen weaknesses, one at a time

Each section says what the flaw is in plain words, how to see it yourself on the
breakable build, and what the fix does. The code for both sits side by side in
`glasshouse/weaknesses/<name>.py`.

---

## GH-01 · Search text becomes part of the SQL (CWE-89)

**The flaw.** The search box drops your text straight into a SQL query. A search
for `zzz%' OR '1'='1' -- ` makes the "does this name match?" test always true, so
the shop returns every plant instead of none.

**See it.** On the breakable build, search that string. The whole catalogue comes
back for a plant that does not exist.

**The fix.** Hand the text to the database as a separate value (a parameter), so
it can only ever be searched for, never run. `%` and `_` are escaped too, because
they are wildcards inside `LIKE`.

## GH-02 · Search text comes back as HTML (CWE-79)

**The flaw.** The search term is echoed onto the results page marked as "safe
HTML", so `<script>…</script>` in the box runs in the visitor's browser.

**See it.** Search `<script>alert(1)</script>` on the breakable build.

**The fix.** Escape the term on the way out, so `<` becomes `&lt;` and the browser
shows it as text.

## GH-03 · A review runs as a script for every visitor (CWE-79)

**The flaw.** A product review is stored as written and shown to everyone without
escaping, so one attacker's `<script>` runs for every later visitor. Stored XSS is
worse than reflected because the victim only has to look at the page.

**See it.** Log in, post a review containing a script tag, then reload the product.

**The fix.** Escape on the way out. The database keeps exactly what was written;
each page decides how to show it.

## GH-04 · A guide name can point at any file (CWE-22)

**The flaw.** The care-guide viewer builds a file path from the `name` in the URL,
so `?name=../app.py` walks out of the guides folder and reads the shop's own code.

**See it.** Visit `/guides?name=../app.py` on the breakable build.

**The fix.** Look the name up in a list of the guides that actually exist. The
user's text never becomes part of a path, so there is nowhere to walk to.

## GH-05 · Another website can change your email (CWE-352)

**The flaw.** "Change email" accepts any POST that carries your login cookie. The
browser sends that cookie even when the request comes from another site, so a
hidden form on a page you visit can change your address while you are logged in.

**See it.** The attack harness posts to `/account/email` with no token and the
email changes.

**The fix.** Every form carries a random token that only the shop's own pages can
read, and the server checks it on each change.

## GH-06 · The admin page never asks who you are (CWE-862)

**The flaw.** `/admin` lists every customer and order and never checks the
visitor. "Nobody links to it" is not a lock.

**See it.** Visit `/admin` as a normal customer, or signed out, on the breakable
build.

**The fix.** Check the logged-in user is an admin first, and answer `404` to
everyone else so the page's existence is not even confirmed.

## GH-07 · Order numbers open other people's orders (CWE-639)

**The flaw.** `/orders/1001` shows order 1001 to anyone logged in, so changing the
number walks through every customer's orders and delivery addresses.

**See it.** Sign up fresh (you own no orders) and open `/orders/1001`.

**The fix.** Make ownership part of the lookup: fetch the order only where it
belongs to the current user. There is no order to leak, and the answer is the same
`404` whether or not it exists.

## GH-08 · Signing up can include making yourself admin (CWE-915)

**The flaw.** Sign-up copies every field the form sends into the new account. The
page shows three boxes, but adding a fourth, `role=admin`, makes an admin.

**See it.** POST a sign-up with an extra `role=admin` field, then open `/admin`.

**The fix.** Take only the three fields sign-up is meant to set, and always write
`role = customer`.

## GH-09 · The browser decides the price (CWE-602)

**The flaw.** The add-to-basket form carries the price in a hidden field, and the
shop trusts it. Hidden means hidden from the page, not from the person.

**See it.** The harness adds a ₹1,450 monstera with `price=1`.

**The fix.** Ignore any price from the browser and read it from the catalogue.

## GH-10 · Buying minus three plants earns money (CWE-1284)

**The flaw.** Quantity is taken as any whole number, so `-3` makes a negative line
total that takes money off the bill.

**See it.** Add a plant with quantity `-3` and look at the basket.

**The fix.** Require a quantity between 1 and 20, and reject the rest.

## GH-11 · One coupon works again and again (CWE-837)

**The flaw.** Checkout applies every code in the coupon list, so the same 10% code
sent twelve times compounds to most of the price off.

**See it.** Check out with `MONSOON10` repeated a dozen times.

**The fix.** One coupon per order. Take the best code and apply it once.

## GH-12 · A gift card can be spent twice at once (CWE-362)

**The flaw.** Checkout reads the gift-card balance, decides there is enough, then
writes the new balance. Two orders that arrive together both read the old balance
and both are allowed, so a ₹500 card pays for two ₹340 orders.

**See it.** The harness fires two checkouts with the same card at the same moment;
both succeed.

**The fix.** Check and subtract in one statement (`… WHERE balance >= ?`). The
database runs the two orders one after the other, so the second sees the first.

## GH-13 · Leaked passwords can be looked up (CWE-916)

**The flaw.** Passwords are stored as unsalted MD5. The same password always makes
the same hash, so one ready-made table reverses them all the moment the database
leaks.

**See it.** `attack --leaked-db instance/breakable.db` reverses the admin's
password from the dump alone.

**The fix.** scrypt with a random salt for each account. A lookup table is
useless and each guess is slow. (A very common password still falls to a patient
attacker, which is why GH-15 and strong passwords matter too.)

## GH-14 · The session key is in every tutorial (CWE-1391)

**The flaw.** The cookie that proves you are logged in is signed with the key
`"dev"`. Anyone who knows it can sign their own cookie and become any user.

**See it.** The harness signs a cookie with `"dev"` and is let in as the admin.

**The fix.** Generate a random key once, keep it in a file outside the code that
only the owner can read, and load it at startup.

## GH-15 · Unlimited guesses at a password (CWE-307)

**The flaw.** Login never counts wrong tries, so a script can guess passwords as
fast as it likes.

**See it.** The harness makes eight wrong guesses and is never slowed.

**The fix.** Allow five wrong tries per account per address in fifteen minutes,
then make them wait. Counting both account and address means a stranger cannot
lock a real customer out from somewhere else.

## GH-16 · The login page forwards you anywhere (CWE-601)

**The flaw.** Login sends you to whatever `next` says, including another site, so
a link to the real shop can bounce you to a copycat that harvests your password.

**See it.** Log in through `/login?next=https://evil.test/phish`.

**The fix.** Only follow `next` when it is a path on this shop. Browsers read `//`
and `/\` as another site, so a check for a leading slash alone is not enough.
