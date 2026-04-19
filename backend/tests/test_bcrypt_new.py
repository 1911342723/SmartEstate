import bcrypt

pw = "123456"
salt = bcrypt.gensalt()
hashed = bcrypt.hashpw(pw.encode("utf-8"), salt)

print("Salt:", salt)
print("Hashed:", hashed)
print("Length:", len(hashed))
print("Checking newly created...")
print(bcrypt.checkpw(pw.encode("utf-8"), hashed))
