
import os
import hashlib
import hmac

def hash_password(password):
    salt = os.urandom(16)

    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=32
    )

    return salt, password_hash


def verify_password(password, salt, stored_hash):
    candidate_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=32
    )

    return hmac.compare_digest(candidate_hash, stored_hash)


# Registration
password = "MyStrongPassword123!"
salt, stored_hash = hash_password(password)

print("Password registered successfully.")

# Login with the correct password
print(verify_password(password, salt, stored_hash))
# True

# Login with an incorrect password
print(verify_password("wrongpassword", salt, stored_hash))
# False
