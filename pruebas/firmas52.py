import hashlib, os, random, subprocess, sys, time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec, padding, rsa, utils

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/sha512.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
taller es base
uno es region con base mas 20480 y 4096
dos es region con base mas 24576 y 1024
tres es region con base mas 28672 y 64

funcion lee con destino y texto
    para cada i desde 1 hasta cociente con largo de texto y 2
        a es elemento i por 2 menos 1 de texto
        b es elemento i por 2 de texto
        si a es mayor que 57
            a es a menos 39
        fin
        si b es mayor que 57
            b es b menos 39
        fin
        elemento i de destino es (a menos 48) por 16 mas b menos 48
    fin
fin

funcion a_letra con n
    pon_en_puerto con 1016 y n mas 48 mas 39 por (cociente con n y 10)
fin

funcion ensena con sale
    para cada i desde 1 hasta largo de sale
        a_letra con (cociente con (elemento i de sale) y 16)
        a_letra con (elemento i de sale) resto 16
    fin
    escribe ""
fin

funcion di con vale
    si vale
        escribe "vale"
    si no
        escribe "no"
    fin
fin

funcion prueba_rsa con mide y exponente y clase y huella y firma_mide
    si no (abre_rsa con taller y uno y 1 y mide y exponente y uno y 1025 y firma_mide)
        escribe "no"
        devuelve nada
    fin
    si clase es 1
        di con (cuadra_pkcs con taller y mide y huella)
    si no
        di con (cuadra_pss con taller y mide y huella)
    fin
fin
"""

azar = random.Random(52)
SUCIA = """para cada i desde 1 hasta 2048
    elemento i de (region con taller y 2048 y 8) es 9223372036854775807
fin"""
fuente, esperado = [CABEZA], []
RESUMEN = {32: hashes.SHA256(), 48: hashes.SHA384(), 64: hashes.SHA512()}


def caso(renglones, sale):
    fuente.append(renglones)
    esperado.append(sale)


for n in (0, 1, 111, 112, 113, 127, 128, 129, 239, 240, 300, 1500):
    letras = azar.randbytes(n)
    for mide, cual in ((48, "sha384"), (64, "sha512")):
        lee = 'lee con uno y "%s"\n' % letras.hex() if n else ""
        caso(lee + "sha_larga con taller y uno y 1 y %d y (region con base mas 28672 y %d)\nensena con (region con base mas 28672 y %d)" % (n, mide, mide),
             hashlib.new(cual, letras).hexdigest())


def prueba_ec(curva, publica, huella, r, s, sale):
    fuente[-1] += "\n" + SUCIA
    mide = curva.key_size // 8
    punto = publica if isinstance(publica, bytes) else publica.x.to_bytes(mide, "big") + publica.y.to_bytes(mide, "big")
    caso('lee con uno y "%s"\nlee con dos y "%s"\nlee con tres y "%s"\ndi con (cuadra_ec con taller y %d y uno y 1 y (region con base mas 28672 y %d) y dos y 1 y %d)'
         % (punto.hex(), (r.to_bytes(mide, "big") + s.to_bytes(mide, "big")).hex(), huella.hex(), mide, len(huella), mide + 1),
         "vale" if sale else "no")


ORDEN = {256: 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551,
         384: 0xffffffffffffffffffffffffffffffffffffffffffffffffc7634d81f4372ddf581a0db248b0a77aecec196accc52973}
for curva in (ec.SECP256R1(), ec.SECP384R1()):
    n = ORDEN[curva.key_size]
    mide = curva.key_size // 8
    for secreto, largo in ((None, 32), (None, 48), (None, 64), (1, 32), (2, 48), (n - 1, 32), (n - 2, 48)):
        llave = ec.derive_private_key(secreto or azar.randrange(1, n), curva)
        publica = llave.public_key().public_numbers()
        for huella in (azar.randbytes(largo), bytes(largo), b"\xff" * largo):
            r, s = utils.decode_dss_signature(llave.sign(huella, ec.ECDSA(utils.Prehashed(RESUMEN[largo]))))
            prueba_ec(curva, publica, huella, r, s, True)
        prueba_ec(curva, publica, huella, r, n - s, True)
        prueba_ec(curva, publica, huella, s, r, False)
        prueba_ec(curva, publica, bytes([huella[0] ^ 128]) + huella[1:], r, s, False)
    for r_malo, s_malo in ((0, s), (r, 0), (0, 0), (n, s), (r, n), (r + n if r + n < 2 ** curva.key_size else n, s), (1, 1)):
        prueba_ec(curva, publica, huella, r_malo, s_malo, False)
    torcido = publica.x.to_bytes(mide, "big") + (publica.y ^ 1).to_bytes(mide, "big")
    prueba_ec(curva, torcido, huella, r, s, False)
    prueba_ec(curva, bytes(2 * mide), huella, r, s, False)
    prueba_ec(curva, b"\xff" * (2 * mide), huella, r, s, False)
    igual = ec.derive_private_key(1, curva).public_key().public_numbers()
    prueba_ec(curva, igual, (n - 7).to_bytes(mide, "big"), 7, 7, False)


def prueba_rsa(llave, clase, huella, firma, sale, modulo=None, exponente=None):
    fuente[-1] += "\n" + SUCIA
    cuenta = llave.public_key().public_numbers()
    mide = llave.key_size // 8
    letras = (modulo or cuenta.n).to_bytes(mide, "big")
    caso('lee con uno y "%s"\nlee con (region con base mas 21504 y 1024) y "%s"\nlee con tres y "%s"\nprueba_rsa con %d y %d y %d y (region con base mas 28672 y %d) y %d'
         % (letras.hex(), firma.hex(), huella.hex(), mide, exponente or cuenta.e, clase, len(huella), len(firma)),
         "vale" if sale else "no")


def a_mano(llave, relleno):
    secretos = llave.private_numbers()
    return pow(int.from_bytes(relleno, "big"), secretos.d, secretos.public_numbers.n).to_bytes(llave.key_size // 8, "big")


FICHA = {32: "3031300d060960864801650304020105000420", 48: "3041300d060960864801650304020205000430",
         64: "3051300d060960864801650304020305000440"}
for bits, exponente in ((2048, 65537), (2048, 3), (3072, 65537), (4096, 65537)):
    llave = rsa.generate_private_key(exponente, bits)
    mide = bits // 8
    for largo, cual in RESUMEN.items():
        huella = azar.randbytes(largo)
        firma = llave.sign(huella, padding.PKCS1v15(), utils.Prehashed(cual))
        prueba_rsa(llave, 1, huella, firma, True)
        prueba_rsa(llave, 2, huella, firma, False)
        prueba_rsa(llave, 1, huella[::-1], firma, False)
        firma = llave.sign(huella, padding.PSS(padding.MGF1(cual), largo), utils.Prehashed(cual))
        prueba_rsa(llave, 2, huella, firma, True)
        prueba_rsa(llave, 1, huella, firma, False)
        prueba_rsa(llave, 2, huella, firma[:-1] + bytes([firma[-1] ^ 1]), False)
        firma = llave.sign(huella, padding.PSS(padding.MGF1(cual), largo - 1), utils.Prehashed(cual))
        prueba_rsa(llave, 2, huella, firma, False)
    huella = azar.randbytes(32)
    final = bytes.fromhex(FICHA[32]) + huella
    entero = b"\0\1" + b"\xff" * (mide - 3 - len(final)) + b"\0" + final
    prueba_rsa(llave, 1, huella, a_mano(llave, entero), True)
    prueba_rsa(llave, 1, huella, a_mano(llave, b"\0\2" + entero[2:]), False)
    prueba_rsa(llave, 1, huella, a_mano(llave, b"\0\1" + b"\xff" * 8 + b"\0" + final + azar.randbytes(mide - 11 - len(final))), False)
    prueba_rsa(llave, 1, huella, a_mano(llave, entero[:40] + b"\0" + entero[41:]), False)
    firma = a_mano(llave, entero)
    pasada = int.from_bytes(firma, "big") + llave.public_key().public_numbers().n
    if pasada < 2 ** bits:
        prueba_rsa(llave, 1, huella, pasada.to_bytes(mide, "big"), False)
    prueba_rsa(llave, 1, huella, firma[:-1], False)
    prueba_rsa(llave, 1, huella, firma, False, modulo=llave.public_key().public_numbers().n - 1)
    prueba_rsa(llave, 1, huella, entero, False, exponente=1)
chica = rsa.generate_private_key(65537, 1024)
huella = azar.randbytes(32)
prueba_rsa(chica, 1, huella, chica.sign(huella, padding.PKCS1v15(), utils.Prehashed(hashes.SHA256())), False)

fuente.append('escribe "acabado"')
with open("firmas52.fal", "w", encoding="utf-8", newline="\n") as archivo:
    archivo.write("\n".join(fuente) + "\n")
subprocess.run(["fal", "--nucleo", "firmas52.fal"], check=True, stdout=subprocess.DEVNULL)
if os.path.exists("firmas52.txt"):
    os.remove("firmas52.txt")
empieza = time.time()
qemu = subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", "firmas52.bin", "-display", "none",
                         "-serial", "file:firmas52.txt", "-no-reboot"])
dicho = ""
while time.time() < empieza + 600 and "acabado" not in dicho and "X  " not in dicho:
    time.sleep(0.3)
    if os.path.exists("firmas52.txt"):
        with open("firmas52.txt", encoding="utf-8", errors="replace") as serie:
            dicho = serie.read()
qemu.kill()
visto = [linea for linea in dicho.splitlines() if linea]
if visto != esperado + ["acabado"]:
    for i, (a, b) in enumerate(zip(visto, esperado)):
        if a != b:
            print("caso %d: sale %s y tenía que salir %s\n%s" % (i, a, b, fuente[i + 1][:300]))
    sys.exit("las firmas no cuadran:\n" + "\n".join(visto[-6:]))
print("%d cuentas de SHA-384, SHA-512, ECDSA y RSA como las de otra biblioteca, en %.0f s" % (len(esperado), time.time() - empieza))
print("todo bien")
