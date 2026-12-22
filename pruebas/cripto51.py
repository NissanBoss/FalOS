import hashlib, hmac, os, random, subprocess, sys, time
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.poly1305 import Poly1305

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/curva.fal"
usa "comun/poly1305.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
taller es base
uno es region con base mas 4096 y 1024
dos es region con base mas 8192 y 64
sale es region con base mas 12288 y 64

funcion de_letra con letra
    si letra es mayor que 57
        devuelve letra menos 87
    fin
    devuelve letra menos 48
fin

funcion lee con destino y texto
    i es 1
    mientras i por 2 es menor o igual que largo de texto
        elemento i de destino es (de_letra con (elemento i por 2 menos 1 de texto)) por 16 mas de_letra con (elemento i por 2 de texto)
        i es i mas 1
    fin
    devuelve cociente con largo de texto y 2
fin

funcion a_letra con n
    pon_en_puerto con 1016 y n mas 48 mas 39 por (cociente con n y 10)
fin

funcion ensena con cuantos
    para cada i desde 1 hasta cuantos
        a_letra con (cociente con (elemento i de sale) y 16)
        a_letra con (elemento i de sale) resto 16
    fin
    escribe ""
fin
"""

azar = random.Random(51)
fuente, esperado = [CABEZA], []

for n in [0, 1, 55, 56, 63, 64, 65, 119, 120, 128, 500]:
    datos = azar.randbytes(n)
    fuente.append('n es lee con uno y "%s"\nsha256 con taller y uno y 1 y n y sale\nensena con 32' % datos.hex())
    esperado.append(hashlib.sha256(datos).hexdigest())

for n in [0, 7, 64, 200]:
    clave, datos = azar.randbytes(32), azar.randbytes(n)
    fuente.append('n es lee con dos y "%s"\nn es lee con uno y "%s"\nhmac_sha256 con taller y (region con base mas 8192 y 32) y uno y n y sale\nensena con 32'
                  % (clave.hex(), datos.hex()))
    esperado.append(hmac.new(clave, datos, "sha256").hexdigest())

LLENA = (2**130 - 6).to_bytes(17, "little")[:16]
casos = [(azar.randbytes(32), azar.randbytes(n)) for n in (0, 1, 15, 16, 17, 31, 64, 300)]
casos += [(b"\xff" * 32, b"\xff" * 64), (b"\x02" + bytes(31), b"\xff" * 16), (b"\x01" + bytes(31), LLENA + b"\xff" * 16),
          (b"\x02" + bytes(15) + b"\xff" * 16, b"\x02" + bytes(15)), (b"\x01" + bytes(31), b"\xfb" + b"\xfe" * 15 + b"\x01" * 16)]
for clave, datos in casos:
    entero = len(datos) // 16 * 16
    relleno = datos + bytes(-len(datos) % 16)
    fuente.append('n es lee con dos y "%s"\nn es lee con uno y "%s"\nempieza_poly con taller y (region con base mas 8192 y 32)\nmete_poly con taller y uno y 1 y %d\nacaba_poly con taller y sale\nensena con 16'
                  % (clave.hex(), datos.hex(), len(datos)))
    esperado.append(Poly1305.generate_tag(clave, relleno).hex())

P = 2**255 - 19
puntos = [(9).to_bytes(32, "little")] + [azar.randbytes(32) for _ in range(5)] + [b"\xff" * 32, (P - 2).to_bytes(32, "little"), (P + 3).to_bytes(32, "little")]
for punto in puntos:
    secreto = azar.randbytes(32)
    fuente.append('n es lee con uno y "%s"\nn es lee con dos y "%s"\nsi x25519 con taller y uno y dos y sale\n    ensena con 32\nsi no\n    escribe "cero"\nfin'
                  % (secreto.hex(), punto.hex()))
    try:
        esperado.append(X25519PrivateKey.from_private_bytes(secreto).exchange(X25519PublicKey.from_public_bytes(punto)).hex())
    except ValueError:
        esperado.append("cero")
for chico in (0, 1):
    fuente.append('n es lee con uno y "%s"\nn es lee con dos y "%s"\nsi x25519 con taller y uno y dos y sale\n    ensena con 32\nsi no\n    escribe "cero"\nfin'
                  % (azar.randbytes(32).hex(), bytes([chico] + [0] * 31).hex()))
    esperado.append("cero")

fuente.append('escribe "acabado"')
with open("cripto51.fal", "w", encoding="utf-8", newline="\n") as archivo:
    archivo.write("\n".join(fuente) + "\n")
subprocess.run(["fal", "--nucleo", "cripto51.fal"], check=True, stdout=subprocess.DEVNULL)
if os.path.exists("cripto51.txt"):
    os.remove("cripto51.txt")
qemu = subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", "cripto51.bin", "-display", "none",
                         "-serial", "file:cripto51.txt", "-no-reboot"])
hasta = time.time() + 60
dicho = ""
while time.time() < hasta and "acabado" not in dicho and "X  " not in dicho:
    time.sleep(0.3)
    if os.path.exists("cripto51.txt"):
        with open("cripto51.txt", encoding="utf-8", errors="replace") as serie:
            dicho = serie.read()
qemu.kill()
visto = [linea for linea in dicho.splitlines() if linea]
if visto != esperado + ["acabado"]:
    for i, (a, b) in enumerate(zip(visto, esperado)):
        if a != b:
            print("caso %d: sale %s y tenía que salir %s" % (i, a, b))
    sys.exit("la criptografía no cuadra:\n" + "\n".join(visto[-6:]))
print("%d cuentas de SHA-256, HMAC, Poly1305 y X25519, iguales que las de otra biblioteca" % len(esperado))
print("todo bien")
