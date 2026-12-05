from Crypto.PublicKey import ECC
k = ECC.import_key(open("key_a68B3D948c.pem").read())
print("private key as on number: ", hex(k.d))        # private key as one number
print("======================================================")
print(f"public key coordinates: ({k.pointQ.x}, {k.pointQ.y})")   # public point coordinates
