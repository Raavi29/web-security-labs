"""GH-13. Leaked passwords can be looked up (CWE-916)."""

import hashlib
import hmac

from werkzeug.security import check_password_hash, generate_password_hash


class breakable:  # noqa: N801
    """MD5 with no salt. The same password always gives the same hash, so one
    ready-made table answers for every customer of every shop that does this."""

    @staticmethod
    def hash(password):
        return hashlib.md5(password.encode()).hexdigest()  # noqa: S324

    @staticmethod
    def check(stored, password):
        return hmac.compare_digest(stored, breakable.hash(password))


class fixed:  # noqa: N801
    """scrypt with a random salt for each customer. A table is useless, and each
    guess costs real time and memory. A very common password still falls to
    somebody patient, which is why GH-15 and a good password matter too."""

    @staticmethod
    def hash(password):
        return generate_password_hash(password, method="scrypt")

    @staticmethod
    def check(stored, password):
        return check_password_hash(stored, password)
