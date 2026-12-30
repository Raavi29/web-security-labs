# Web security labs

Two small web apps that are **vulnerable on purpose**, so the common web attacks
can be tried safely on your own computer, and then fixed.

| Lab | Built with | Holes to find |
|---|---|---|
| [`xss-lab/`](xss-lab) | Flask | Reflected and stored XSS, CSRF, local file inclusion |
| [`shopnest/`](shopnest) | Express | Broken access control, IDOR, a cart that accepts negative quantities, reusable coupons |

Each folder has its own README with how to run it, what to try and how each hole
would be fixed.

**Never put these online.** Both apps only listen on `127.0.0.1`, the same idea as
DVWA or Juice Shop. Use what you practise here only on systems you own or have
written permission to test.

## About this repo

This is a worked project based on a Tutedude course, and I am still studying it. It is coursework, not original research, and nothing here was submitted to the course.
