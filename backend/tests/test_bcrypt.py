import bcrypt

pw = "123456"
hashed = "$2b$12$WGR3Vd.Jo7p6saEebobzqJOcESTVzUarYvKzWi1vg3pkoWx.JB5pMC"

b_pw = pw.encode("utf-8")
b_hashed = hashed.encode("utf-8")

print("Checking testuser99 with password '123456'...")
print(bcrypt.checkpw(b_pw, b_hashed))
