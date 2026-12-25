import os, random, subprocess, sys, time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from repetidor53 import HOY, celda, junta, papel, publica

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/sha512.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"
usa "comun/curva.fal"
usa "comun/poly1305.fal"
usa "comun/dias.fal"
usa "comun/papeles.fal"
usa "comun/tls.fal"
usa "comun/ed25519.fal"
usa "comun/enlace.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
taller es base
celdas es base mas 16384
bytes es region con base mas 65536 y 4096
eterna es region con base mas 69632 y 32
del_tls es region con base mas 69664 y 32
HOY es %d

funcion prepara con texto y llave y huella
    de_hexa con (region con base mas 65536 y cociente con largo de texto y 2) y texto y 0
    de_hexa con eterna y llave y 0
    de_hexa con del_tls y huella y 0
fin

funcion juzga con mide y sitio y valor
    antes es elemento sitio de bytes
    elemento sitio de bytes es valor
    escribe 0 menos (comprueba_repetidor con taller y bytes y 1 y mide y eterna y del_tls y HOY)
    elemento sitio de bytes es antes
fin

funcion celda_a_celda con mide y cada
    empieza_celdas con celdas
    van es 0
    mientras verdadero
        orden es saca_celda con celdas
        si orden es 7
            orden es elige_version con celdas
        fin
        si orden es menor que 0
            escribe 1000 mas 0 menos orden
            devuelve nada
        fin
        si orden es 0
            si van es mide
                escribe "fin"
                devuelve nada
            fin
            n es cada
            si n es mayor que mide menos van
                n es mide menos van
            fin
            mete_celdas con celdas y bytes y van mas 1 y n
            van es van mas n
        si no
            escribe orden
        fin
    fin
fin
""" % HOY
azar = random.Random(5353)
casos = []
A_LA_VEZ = min(6, os.cpu_count() or 1)


def vale(llave, firmado):
    try:
        Ed25519PublicKey.from_public_bytes(llave).verify(firmado[-64:], firmado[:-64])
        return True
    except InvalidSignature:
        return False


def lee(p):
    if len(p) < 104 or p[0] != 1:
        return None
    extras, i, firmante = p[40:-64], 0, None
    for _ in range(p[39]):
        if i + 4 > len(extras):
            return None
        mide, clase, marcas = int.from_bytes(extras[i:i + 2], "big"), extras[i + 2], extras[i + 3]
        letras = extras[i + 4:i + 4 + mide]
        if len(letras) != mide:
            return None
        if clase == 4:
            if mide != 32 or firmante is not None:
                return None
            firmante = letras
        elif marcas & 1:
            return None
        i += 4 + mide
    if i != len(extras):
        return None
    return {"tipo": p[1], "horas": int.from_bytes(p[2:6], "big"), "clase": p[6], "llave": p[7:39], "firmante": firmante, "todo": p}


def como_debe(todos, eterna, huella):
    vistos, i = {}, 1
    if not todos:
        return 102
    for _ in range(todos[0]):
        if i + 3 > len(todos):
            return 102
        clase, mide = todos[i], int.from_bytes(todos[i + 1:i + 3], "big")
        p = todos[i + 3:i + 3 + mide]
        if len(p) != mide:
            return 102
        if clase in (4, 5):
            if clase in vistos or lee(p) is None:
                return 102
            vistos[clase] = lee(p)
        i += 3 + mide
    if len(vistos) != 2:
        return 106
    suya, del_cifrado = vistos[4], vistos[5]
    if (suya["tipo"], suya["clase"], del_cifrado["tipo"], del_cifrado["clase"]) != (4, 1, 5, 3) or suya["firmante"] is None:
        return 102
    if suya["firmante"] != eterna or not vale(eterna, suya["todo"]):
        return 107
    if not vale(suya["llave"], del_cifrado["todo"]) or del_cifrado["llave"] != huella:
        return 111
    return 108 if min(suya["horas"], del_cifrado["horas"]) < HOY * 24 else 0


def prepara(letras):
    return 'prepara con "%s" y "%s" y "%s"' % (letras.hex(), publica(eterna).hex(), huella.hex())


eterna, de_ahora = (Ed25519PrivateKey.from_private_bytes(azar.randbytes(32)) for _ in range(2))
huella = azar.randbytes(32)
con_extra = dict(con_firmante=True, extras=b"\0\2\x09\0ab", cuantos_extras=1)
buenos = [
    junta([(4, papel(4, 1, publica(de_ahora), eterna, con_firmante=True)), (5, papel(5, 3, huella, de_ahora))]),
    junta([(1, azar.randbytes(90)), (5, papel(5, 3, huella, de_ahora, horas=HOY * 24)), (2, b""), (4, papel(4, 1, publica(de_ahora), eterna, **con_extra)),
           (7, azar.randbytes(60))]),
    junta([(4, papel(4, 1, publica(de_ahora), eterna, con_firmante=True)), (5, papel(5, 3, huella, de_ahora, horas=HOY * 24 - 1))]),
]
for todos in buenos:
    toques = [(1, todos[0], len(todos))]
    de_estructura = [i for i in range(len(todos)) if azar.random() < 0.2 or i < 60]
    toques += [(i + 1, azar.choice([0, 1, 2, 3, 4, 5, 255, todos[i] ^ 1 << azar.randrange(8)]), len(todos)) for i in de_estructura]
    toques += [(1, todos[0], mide) for mide in range(0, len(todos), 9)]
    toques += [(1, n, len(todos)) for n in range(12)]
    for sitio, valor, mide in toques:
        torcido = bytearray(todos)
        torcido[sitio - 1] = valor
        casos.append((prepara(todos), "juzga con %d y %d y %d" % (mide, sitio, valor), [como_debe(bytes(torcido[:mide]), publica(eterna), huella)]))


def celdas_que_salen(tira):
    ancho, i, salen = 2, 0, []
    while True:
        if len(tira) - i < ancho + 1:
            return salen + ["fin"]
        orden, j = tira[i + ancho], i + ancho + 1
        if (orden == 7) != (ancho == 2):
            return salen + [1102]
        mide = 509
        if orden == 7 or orden >= 128:
            if len(tira) - i < ancho + 3:
                return salen + ["fin"]
            mide, j = int.from_bytes(tira[j:j + 2], "big"), j + 2
            if mide > 20000:
                return salen + [1102]
        if j + mide > len(tira):
            return salen + ["fin"]
        if any(tira[i:i + ancho]) or orden in (3, 4, 6):
            return salen + [1102]
        if orden == 7:
            sabe = {int.from_bytes(tira[k:k + 2], "big") for k in range(j, j + mide, 2)} & {4, 5}
            if mide % 2 or not sabe:
                return salen + [1102 if mide % 2 else 1101]
            orden, ancho = max(sabe), 4
        if orden == 0:
            return salen + ["fin"] if j + mide == len(tira) else None
        salen.append(orden)
        i = j + mide


for vez in range(120):
    tira = celda(7, b"\0\3\0\4\0\5" if vez % 3 else b"\0\4", 2) + celda(129, azar.randbytes(azar.randrange(300)))
    tira += celda(128, b"") + celda(130, bytes(38)) + celda(8, bytes(20)) + celda(azar.randrange(1, 256), bytes(5))
    tira = bytearray(tira)
    if vez > 8:
        for _ in range(azar.randrange(1, 4)):
            tira[azar.choice([azar.randrange(20), azar.randrange(len(tira))])] = azar.randrange(256)
    tira = bytes(tira[:azar.choice([len(tira), azar.randrange(1, len(tira))])])
    salen = celdas_que_salen(tira)
    if salen:
        casos.append((prepara(tira), "celda_a_celda con %d y %d" % (len(tira), azar.choice([1, 7, 200, 4096])), salen))


def lanza(cual):
    nombre, puesto, fuente = "enlace53_%d" % cual, None, [CABEZA]
    for preparado, cuenta, _ in casos[cual::A_LA_VEZ]:
        if preparado != puesto:
            fuente.append(preparado)
            puesto = preparado
        fuente.append(cuenta)
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write("\n".join(fuente + ['escribe "acabado"']) + "\n")
    subprocess.run(["fal", "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    if os.path.exists(nombre + ".txt"):
        os.remove(nombre + ".txt")
    return subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none",
                             "-serial", "file:%s.txt" % nombre, "-no-reboot"])


def dicho(cual):
    if not os.path.exists("enlace53_%d.txt" % cual):
        return ""
    with open("enlace53_%d.txt" % cual, encoding="utf-8", errors="replace") as serie:
        return serie.read()


empieza = time.time()
maquinas = [lanza(cual) for cual in range(A_LA_VEZ)]
while time.time() < empieza + 900 and not all("acabado" in dicho(cual) or "X  " in dicho(cual) for cual in range(A_LA_VEZ)):
    time.sleep(0.5)
for maquina in maquinas:
    maquina.kill()
veredictos = []
for cual in range(A_LA_VEZ):
    visto = [linea for linea in dicho(cual).splitlines() if linea]
    van = 0
    for _, cuenta, salen in casos[cual::A_LA_VEZ]:
        if visto[van:van + len(salen)] != [str(sale) for sale in salen]:
            sys.exit("%s: sale %r y tenía que salir %r" % (cuenta, visto[van:van + len(salen)], salen))
        van += len(salen)
        veredictos += salen
    if visto[van:] != ["acabado"]:
        sys.exit("sobra o falta algo: %r" % visto[van:][:5])
cuenta = {sale: veredictos.count(sale) for sale in (0, 102, 106, 107, 108, 111)}
if not all(cuenta.values()):
    sys.exit("hay un fallo que no se ha probado: %r" % cuenta)
print("%d veredictos sobre papeles y celdas rotas, los mismos que da otro lector, en %.0f s: %r" % (len(veredictos), time.time() - empieza, cuenta))
print("todo bien")
