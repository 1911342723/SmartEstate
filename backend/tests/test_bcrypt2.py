import bcrypt

pw = "123456"
hashed = "$2b$12$aqh/zfaxEVihFrw68UXnJOcESTVzUarYvKzWi1vg3pkoWx.JB5pMC"

b_pw = pw.encode("utf-8")
b_hashed = hashed.encode("utf-8")

print(bcrypt.checkpw(b_pw, b_hashed))
