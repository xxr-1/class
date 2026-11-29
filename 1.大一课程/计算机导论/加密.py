def rsa_encrypt(m, e, n):
    return pow(m, e, n)

def rsa_decrypt(c, d, n):
    return pow(c, d, n)
A_e = 23
A_d = 47
A_n = 91

B_e = 11
B_d = 35
B_n = 65

m1=int(input("输入甲方明文"))
m2=int(input("输入乙方明文"))
c1 = rsa_encrypt(m1, B_e, B_n)
m1_decrypted = rsa_decrypt(c1, B_d, B_n)

print("甲 -> 乙")
print("原文:", m1)
print("密文:", c1)
print("解密后:", m1_decrypted)

print()

c2 = rsa_encrypt(m2, A_e, A_n)

m2_decrypted = rsa_decrypt(c2, A_d, A_n)

print("乙 -> 甲")
print("原文:", m2)
print("密文:", c2)
print("解密后:", m2_decrypted)
