import bcrypt

pw = "123456"
hashed = "$2b$12$WGR3Vd.Jo7p6saEebobzquUsKiLNozCa707Y.Ag928AEjYlQ05uGe"

b_pw = pw.encode("utf-8")
b_hashed = hashed.encode("utf-8")

print(bcrypt.checkpw(b_pw, b_hashed))
