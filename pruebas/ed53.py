import os, random, subprocess, sys, time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/sha512.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"
usa "comun/curva.fal"
usa "comun/ed25519.fal"

taller es final_del_nucleo mas 4096
taller es taller menos taller resto 4096

funcion prueba con llave y mensaje y cuantos y firma
    para cada i desde 1 hasta 1024
        elemento i de (region con taller y 1024 y 8) es 9223372036854775807
    fin
    bytes es region con taller mas 8192 y 2048
    de_hexa con (region con taller mas 8192 y 32) y llave y 0
    de_hexa con (region con taller mas 8232 y 64) y firma y 0
    si cuantos es mayor que 0
        de_hexa con (region con taller mas 8296 y cuantos) y mensaje y 0
    fin
    si cuadra_ed con taller y bytes y 1 y bytes y 105 y cuantos y bytes y 41
        escribe "vale"
    si no
        escribe "no"
    fin
fin
"""
P = 2 ** 255 - 19
L = 2 ** 252 + 27742317777372353535851937790883648493
azar = random.Random(53)
fuente, esperado, van = [CABEZA], [], []


def caso(que, llave, mensaje, firma, sale=None):
    if sale is None:
        try:
            Ed25519PublicKey.from_public_bytes(llave).verify(firma, mensaje)
            sale = True
        except InvalidSignature:
            sale = False
    fuente.append('prueba con "%s" y "%s" y %d y "%s"' % (llave.hex(), mensaje.hex(), len(mensaje), firma.hex()))
    esperado.append("vale" if sale else "no")
    van.append(que)


def tuerce(letras, bit):
    torcidas = bytearray(letras)
    torcidas[bit // 8] ^= 1 << bit % 8
    return bytes(torcidas)


DEL_RFC = [
    ("d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "",
     "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e065224901555fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
    ("3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72",
     "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
    ("fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025", "af82",
     "6291d657deec24024827e69c3abe01a30ce548a284743a445e3680d7db5ac3ac18ff9b538d16f290ae67f760984dc6594a7c15e9716ed28dc027beceea1ec40a"),
]
for llave, mensaje, firma in DEL_RFC:
    caso("RFC 8032", bytes.fromhex(llave), bytes.fromhex(mensaje), bytes.fromhex(firma), True)

for mide in (0, 1, 32, 47, 48, 63, 64, 76, 140, 191, 192, 500, 1024):
    secreta = Ed25519PrivateKey.from_private_bytes(azar.randbytes(32))
    llave = secreta.public_key().public_bytes_raw()
    mensaje = azar.randbytes(mide)
    firma = secreta.sign(mensaje)
    caso("buena", llave, mensaje, firma, True)
    for _ in range(3):
        caso("firma con un bit cambiado", llave, mensaje, tuerce(firma, azar.randrange(512)))
        caso("llave con un bit cambiado", tuerce(llave, azar.randrange(256)), mensaje, firma)
    if mensaje:
        caso("mensaje con un bit cambiado", llave, tuerce(mensaje, azar.randrange(8 * mide)), firma, False)
    ese = int.from_bytes(firma[32:], "little")
    caso("S más el orden", llave, mensaje, firma[:32] + (ese + L).to_bytes(32, "little"), False)
    caso("firma de otro mensaje", llave, mensaje, secreta.sign(mensaje + b"."), False)

for ese in (0, 1, L - 1, L, L + 1, 2 ** 253, 2 ** 256 - 1):
    caso("S en el borde", llave, mensaje, firma[:32] + ese.to_bytes(32, "little"), False)
for y in (P, P + 1, P + 3, 2 ** 255 - 1):
    for signo in (0, 2 ** 255):
        caso("llave que no cabe", (y + signo).to_bytes(32, "little"), mensaje, firma, False)
for y in range(2, 14):
    caso("llave cualquiera", y.to_bytes(32, "little"), mensaje, firma)
caso("R a ceros", llave, mensaje, bytes(32) + firma[32:], False)
caso("todo a ceros", bytes(32), mensaje, bytes(64))
caso("todo a unos", b"\xff" * 32, mensaje, b"\xff" * 64, False)

fuente.append('escribe "acabado"')
with open("ed53.fal", "w", encoding="utf-8", newline="\n") as archivo:
    archivo.write("\n".join(fuente) + "\n")
subprocess.run(["fal", "--nucleo", "ed53.fal"], check=True, stdout=subprocess.DEVNULL)
if os.path.exists("ed53.txt"):
    os.remove("ed53.txt")
empieza = time.time()
qemu = subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", "ed53.bin", "-display", "none",
                         "-serial", "file:ed53.txt", "-no-reboot"])
dicho = ""
while time.time() < empieza + 600 and "acabado" not in dicho and "X  " not in dicho:
    time.sleep(0.3)
    if os.path.exists("ed53.txt"):
        with open("ed53.txt", encoding="utf-8", errors="replace") as serie:
            dicho = serie.read()
qemu.kill()
visto = [linea for linea in dicho.splitlines() if linea]
if visto != esperado + ["acabado"]:
    for i, (a, b) in enumerate(zip(visto, esperado)):
        if a != b:
            print("%s: sale %s y tenía que salir %s\n%s" % (van[i], a, b, fuente[i + 1]))
    sys.exit("las firmas Ed25519 no cuadran:\n" + "\n".join(visto[-6:]))
print("%d firmas Ed25519 (%d buenas) como las de otra biblioteca, en %.0f s"
      % (len(esperado), esperado.count("vale"), time.time() - empieza))
print("todo bien")
