import hashlib, os, re, struct, subprocess, sys, time
from argon2.low_level import hash_secret_raw, Type

CLAVE = "larga y buena"
def donde_guardado(todo):
    for m in re.finditer(rb"GUARDADO\.IMG", todo):
        i = m.start()
        if todo[i - 1] in (12, 14):
            return struct.unpack("<I", todo[i - 31:i - 27])[0] * 2048
    raise AssertionError("no encuentro guardado.img en la imagen")


def ranuras(imagen):
    todo, donde = guardado(imagen)
    return [todo[donde + 4096 + r * 16384:donde + 4096 + (r + 1) * 16384] for r in (0, 1)]


def pagina_cero(imagen):
    todo, donde = guardado(imagen)
    return todo[donde:donde + 4096]


def claves_pen(llave):
    return hashlib.blake2b(b"pendrive:", key=llave, digest_size=64).digest()


def llave_con(ranura, clave):
    huella = hash_secret_raw(clave.encode(), ranura[16:32], 2, 19456, 1, 64, Type.ID)
    if huella[:32] != ranura[32:64]:
        return None
    return bytes(a ^ b for a, b in zip(huella[32:], ranura[64:96]))


def firma_buena(ranura, llave):
    sin_firma = ranura[:108] + bytes(32) + ranura[140:]
    return hashlib.blake2b(sin_firma, key=claves_pen(llave)[32:], digest_size=32).digest() == ranura[108:140]


def cabeza_clara(ranura, llave):
    nonce = bytes([ranura[96] ^ 1]) + ranura[97:108]
    junto = chacha20(claves_pen(llave)[:32], nonce, ranura[0:16] + ranura[140:176] + ranura[176:180] + ranura[260:264])
    claro = bytearray(ranura[:512])
    claro[0:16] = junto[0:16]
    claro[140:176] = junto[16:52]
    claro[176:180] = junto[52:56]
    claro[260:264] = junto[56:60]
    assert claro[0:8] == b"FALPEN01", "la cabecera no se descifra"
    return bytes(claro)


def seq_de(ranura, llave):
    return struct.unpack("<I", cabeza_clara(ranura, llave)[8:12])[0]


def llave_de(imagen, clave=None):
    for ranura in ranuras(imagen):
        llave = llave_con(ranura, clave or CLAVE)
        if llave and firma_buena(ranura, llave):
            return llave
    raise AssertionError("la contraseña no abre ninguna copia")


def ranura_nueva(imagen, llave=None):
    llave = llave or llave_de(imagen)
    buenas = [r for r in ranuras(imagen) if firma_buena(r, llave)]
    return max(buenas, key=lambda r: seq_de(r, llave))


def seq_mayor(imagen, llave=None):
    llave = llave or llave_de(imagen)
    return max(seq_de(r, llave) for r in ranuras(imagen) if firma_buena(r, llave))


def intentos_claros(imagen):
    cero = pagina_cero(imagen)
    cifrado = cero[512:520] + cero[544:640]
    if hashlib.blake2b(cifrado, key=cero[:32], digest_size=16).digest() != cero[640:656]:
        return None
    return chacha20(cero[:32], cero[32:44], cifrado)


def contador(imagen):
    claro = intentos_claros(imagen)
    if claro is None:
        return 0
    if claro[:4] == b"MAL1":
        return claro[4]
    if claro[:4] == b"BOR1":
        return "borrado"
    raise AssertionError(claro[:8])


def pon_intentos(todo, donde, n, claro=None):
    if claro is None:
        claro = bytearray(104)
        claro[0:5] = b"MAL1" + bytes([n])
    cero = bytes(todo[donde:donde + 4096])
    cifrado = chacha20(cero[:32], cero[32:44], bytes(claro))
    todo[donde + 512:donde + 520] = cifrado[:8]
    todo[donde + 544:donde + 640] = cifrado[8:]
    todo[donde + 640:donde + 656] = hashlib.blake2b(cifrado, key=cero[:32], digest_size=16).digest()


def horas(imagen):
    claro = intentos_claros(imagen)
    if claro is None or claro[8:12] != b"HOR1":
        return []
    vistas = []
    for i in range(10):
        e = claro[12 + i * 8:20 + i * 8]
        if e[6] == 1:
            vistas.append((e[0], e[1], e[2], e[3] | e[4] << 8 | e[5] << 16))
    return vistas


def rescate(ranura):
    return b"REC1" + ranura[180:260]


def letrero_de(ranura):
    largo = ranura[428]
    if not 0 < largo <= 80:
        return None
    if hashlib.blake2b(ranura[428:509], key=bytes(32), digest_size=4).digest() != ranura[424:428]:
        return None
    return ranura[429:429 + largo]


def parece_ruido(trozo):
    assert len(trozo) >= 4096
    for marca in (b"FALPEN", b"CER3", b"SEL1", b"REC1", b"PAN1", b"PAN2", b"MEN1", b"MAL1", b"BOR1", b"HOR1", b"COP1", b"HEC1"):
        assert marca not in trozo[:65536], "en el pendrive se lee %r" % marca
    assert bytes(16) not in trozo, "en el pendrive hay ceros seguidos"
    vistos = set()
    for i in range(0, len(trozo) - 15, 16):
        assert trozo[i:i + 16] not in vistos, "en el pendrive se repiten los 16 bytes del %d" % i
        vistos.add(trozo[i:i + 16])
    cuenta = [0] * 256
    for b in trozo:
        cuenta[b] += 1
    media = len(trozo) / 256
    chi = sum((c - media) ** 2 / media for c in cuenta)
    assert chi < 400, "no parece azar: chi cuadrado %d" % chi
MIDE_GUARDADO = 987136
PAGINA = 4096
TECLA = {" ": "spc", '"': "shift-2", "(": "shift-8", ")": "shift-9", "-": "slash", "_": "shift-slash",
         ".": "dot", ",": "comma", ":": "shift-dot", "ñ": "semicolon",
         "á": "apostrophe a", "é": "apostrophe e", "í": "apostrophe i", "ó": "apostrophe o", "ú": "apostrophe u"}
TECLA.update({letra: "shift-" + letra.lower() for letra in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"})
ABREN = ("si", "mientras", "repite", "para", "funcion")

CUENTAS = '''
funcion doble con n
    devuelve n por 2
fin
para cada i desde 1 hasta 3
    escribe doble con i
fin
escribe "año y canción"
'''


class Ordenador:
    def __init__(self, nombre, imagen):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "1024", "-machine", "q35", "-device", "intel-iommu,intremap=on",
             "-device", "qemu-xhci,id=x", "-cpu", "max", "-kernel", "sistema.bin", "-initrd", "disco.img",
             "-blockdev", "driver=raw,node-name=p,file.driver=file,file.filename=" + imagen,
             "-device", "usb-storage,bus=x.0,drive=p,id=pen",
             "-display", "none", "-serial", "file:" + self.serie, "-monitor", "stdio", "-no-reboot"],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 1, 90)
        time.sleep(2)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def pulsa(self, *teclas):
        for tecla in teclas:
            self.pide("sendkey " + tecla)

    def escribe(self, texto):
        for letra in texto:
            self.pulsa(*TECLA.get(letra, letra).split())

    def orden(self, texto, pausa=1.5):
        self.escribe(texto)
        self.pide("sendkey ret", pausa)

    def programa(self, codigo):
        previa = None
        for linea in codigo.strip("\n").split("\n"):
            quiere = len(linea) - len(linea.lstrip(" "))
            sangria = 0
            if previa is not None:
                sangria = len(previa) - len(previa.lstrip(" "))
                if previa.strip().split(" ")[0] in ABREN:
                    sangria += 4
                self.pulsa("ret")
            while sangria > quiere:
                self.pulsa("backspace")
                sangria -= 4
            self.escribe(" " * (quiere - sangria) + linea.strip())
            previa = linea

    def compila(self, codigo, nombre):
        self.orden("lanza fal")
        self.orden("teclado 1", 0.5)
        self.programa(codigo)
        self.pide("sendkey end", 0.5)
        self.escribe(nombre)
        self.pide("sendkey ret", 2)

    def deja_fal(self):
        self.pide("sendkey esc", 0.5)
        self.orden("para 1")

    def abre(self):
        self.espera("pendrive: cerrado")
        time.sleep(1)
        self.orden(CLAVE)
        self.espera("pendrive: abierto", 1, 150)
        time.sleep(1)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, veces=1, segundos=240):
        hasta = time.time() + segundos
        while time.time() < hasta:
            if self.dicho().count(frase) >= veces:
                return
            time.sleep(0.3)
        self.falla("no dice " + frase)

    def en_pantalla(self, *frases):
        time.sleep(1.5)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 3)
        memoria = open(self.nombre + ".mem", "rb").read()
        for frase in frases:
            patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
            if not re.search(patron, memoria, re.S):
                self.falla("no está en la pantalla: " + frase)

    def no_dice(self, *frases):
        for frase in frases:
            if frase in self.dicho():
                self.falla("no debía decir " + frase)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        print(self.dicho())
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("Apuntar los intentos ha tumbado a FalOS")


def lee(imagen):
    with open(imagen, "rb") as archivo:
        return archivo.read()


def chacha20(clave, nonce, texto):
    def gira(x, n):
        return ((x << n) | (x >> (32 - n))) & 0xFFFFFFFF

    def cuarto(e, a, b, c, d):
        for q, r, s, n in ((a, b, d, 16), (c, d, b, 12), (a, b, d, 8), (c, d, b, 7)):
            e[q] = (e[q] + e[r]) & 0xFFFFFFFF
            e[s] = gira(e[s] ^ e[q], n)

    claro = bytearray()
    for i in range(0, len(texto), 64):
        estado = [0x61707865, 0x3320646E, 0x79622D32, 0x6B206574,
                  *struct.unpack("<8I", clave), 1 + i // 64, *struct.unpack("<3I", nonce)]
        e = estado[:]
        for vuelta in range(10):
            for q in ((0, 4, 8, 12), (1, 5, 9, 13), (2, 6, 10, 14), (3, 7, 11, 15),
                      (0, 5, 10, 15), (1, 6, 11, 12), (2, 7, 8, 13), (3, 4, 9, 14)):
                cuarto(e, *q)
        flujo = struct.pack("<16I", *[(x + y) & 0xFFFFFFFF for x, y in zip(e, estado)])
        claro += bytes(a ^ b for a, b in zip(texto[i:i + 64], flujo))
    return bytes(claro)


def guardado(imagen):
    todo = lee(imagen)
    donde = donde_guardado(todo)
    return todo, donde


def zona(imagen):
    todo, donde = guardado(imagen)
    return todo[donde + 9 * PAGINA:donde + MIDE_GUARDADO]


def abre_hecho(imagen, h):
    z = zona(imagen)
    hueco = z[h * 29 * PAGINA:(h + 1) * 29 * PAGINA]
    parece_ruido(hueco)
    claves = hashlib.blake2b(b"hechos:", key=llave_de(imagen), digest_size=64).digest()
    cabecera = chacha20(claves[:32], hueco[8:20], hueco[:8]) + hueco[8:64]
    assert cabecera[:4] == b"HEC1", cabecera[:8]
    total = struct.unpack("<I", cabecera[4:8])[0]
    nonce = cabecera[8:20]
    vista = hashlib.blake2b(cabecera[:20] + bytes(32) + cabecera[52:], key=claves[32:], digest_size=32).digest()
    assert vista == cabecera[20:52], "la firma de la cabecera no cuadra"
    claro = b""
    for c in range(1, (total + 3551) // 3552 + 1):
        n = min(3552, total - (c - 1) * 3552)
        pedazo = hueco[c * PAGINA:c * PAGINA + 32 + n]
        firma = hashlib.blake2b(nonce + bytes([c]) + struct.pack("<I", total) + pedazo[32:], key=claves[32:], digest_size=32).digest()
        assert firma == pedazo[:32], "la firma del pedazo %d no cuadra" % c
        claro += chacha20(claves[:32], bytes([nonce[0] ^ c]) + nonce[1:], pedazo[32:])
    nombre = claro[1:1 + claro[0]]
    autor = claro[18:18 + claro[17]]
    binario, fuente = struct.unpack("<II", claro[50:58])
    assert 64 + binario + fuente == total
    return nombre, autor, claro[64 + binario:]


def abiertos(imagen, llave=None):
    z = zona(imagen)
    claves = hashlib.blake2b(b"hechos:", key=llave or llave_de(imagen), digest_size=64).digest()
    return [h for h in range(8) if chacha20(claves[:32], z[h * 29 * PAGINA + 8:h * 29 * PAGINA + 20], z[h * 29 * PAGINA:h * 29 * PAGINA + 4]) == b"HEC1"]


def fuera_de_su_sitio(antes, despues):
    a, donde = guardado(antes)
    b = lee(despues)
    assert len(a) == len(b)
    assert a[:donde] == b[:donde], "ha escrito fuera de su sitio"
    assert a[donde + MIDE_GUARDADO:] == b[donde + MIDE_GUARDADO:], "ha escrito fuera de su sitio"





def pagina_cero(imagen):
    todo, donde = guardado(imagen)
    return todo[donde:donde + PAGINA]


def mala(o, clave, n):
    o.orden(clave, 1)
    o.espera("cerrojo: mala %d" % n, 1, 240)
    time.sleep(1)


def apaga_de_golpe(o):
    o.qemu.kill()
    o.qemu.wait(20)


def cambia_a(o, quita, imagen, n):
    o.pide("device_del " + quita, 2)
    drive = "p"
    if imagen:
        drive = "d%d" % n
        o.pide("drive_add 0 if=none,id=%s,file=%s,format=raw" % (drive, imagen), 1)
    o.pide("device_add usb-storage,bus=x.0,drive=%s,id=u%d" % (drive, n), 1)
    return "u%d" % n


def abre_con(ranura, clave):
    huella = hash_secret_raw(clave.encode(), ranura[16:32], 2, 19456, 1, 64, Type.ID)
    return huella[:32] == ranura[32:64]


def ranuras(imagen):
    todo, donde = guardado(imagen)
    return [todo[donde + 4096 + r * 16384:donde + 4096 + (r + 1) * 16384] for r in (0, 1)]


def espera_contador(o, imagen, n, segundos=240):
    hasta = time.time() + segundos
    while time.time() < hasta:
        if contador(imagen) == n:
            return
        time.sleep(1)
    o.falla("el contador no vuelve a %d" % n)


NUEVA = "otra aun mejor"
LETRAS = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"


def codigos_en_pantalla(o):
    time.sleep(1.5)
    o.pide("pmemsave 0 134217728 %s.mem" % o.nombre, 3)
    memoria = open(o.nombre + ".mem", "rb").read()
    vistos = set()
    for m in re.finditer(rb"(?:[0-9A-Z].){5}(?:-.(?:[0-9A-Z].){5}){4}", memoria, re.S):
        trozo = m.group(0)
        if len(set(trozo[1::2])) == 1 and all(chr(c) in LETRAS + "-" for c in trozo[0::2]):
            vistos.add(trozo[0::2].decode())
    return vistos


def abre_rescate(ranura, codigo):
    bloque = rescate(ranura)
    huella = hash_secret_raw(codigo.replace("-", "").encode(), bloque[4:20], 2, 19456, 1, 64, Type.ID)
    if huella[:32] != bloque[20:52]:
        return None
    return bytes(a ^ b for a, b in zip(huella[32:], bloque[52:84]))


def en_memoria(o, trozo):
    o.pide("pmemsave 0 134217728 %s.mem" % o.nombre, 3)
    return trozo in open(o.nombre + ".mem", "rb").read()


import datetime

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def como_lo_dice(hora):
    d, m, y, s = hora
    return "%d %s 20%02d, %02d:%02d:%02d UTC" % (d, MESES[m - 1], y, s // 3600, s // 60 % 60, s % 60)


def cerca_de_ahora(hora):
    d, m, y, s = hora
    visto = datetime.datetime(2000 + y, m, d, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=s)
    return abs((datetime.datetime.now(datetime.timezone.utc) - visto).total_seconds()) < 900




VISIBLE = 768 << 20
SECRETO = "berenjena"


def formas(texto):
    b = texto.encode()
    return [re.escape(b), b"".join(re.escape(bytes([c])) + b"." for c in b),
            b"".join(re.escape(bytes([c])) + b"\0{7}" for c in b)]


def esta(memoria, trozo):
    return trozo in memoria


def se_lee(memoria, texto):
    return any(re.search(f, memoria, re.S) for f in formas(texto))


class QuedaParado(Ordenador):
    def __init__(self, nombre, imagen):
        real = subprocess.Popen

        def con_pausa(orden, **otros):
            otros["stdout"] = open(nombre + ".mon", "wb")
            return real(orden + ["-action", "shutdown=pause"], **otros)
        subprocess.Popen = con_pausa
        try:
            super().__init__(nombre, imagen)
        finally:
            subprocess.Popen = real

    def estado(self, pausa=1):
        self.pide("info status", pausa)
        with open(self.nombre + ".mon", "rb") as monitor:
            return monitor.read().decode(errors="replace")

    def volcado(self, hasta=VISIBLE):
        nombre = self.nombre + ".mem"
        if os.path.exists(nombre):
            os.remove(nombre)
        self.pide("pmemsave 0 %d %s" % (hasta, nombre), 1)
        limite = time.time() + 120
        while time.time() < limite:
            if os.path.exists(nombre) and os.path.getsize(nombre) == hasta:
                time.sleep(1)
                return open(nombre, "rb").read()
            time.sleep(0.5)
        self.falla("no sale el volcado de la memoria")


def se_apaga_solo(o, desde, segundos=150):
    while "paused (shutdown)" not in o.estado(0.3):
        if time.time() > desde + segundos:
            o.falla("lleva %d s bloqueado y no se apaga" % segundos)
    tardo = time.time() - desde
    o.espera("cerrojo: no ha entrado nadie, borro y apago", 1, 5)
    o.espera("memoria: megas", 1, 5)
    return tardo


def sigue_encendido(o):
    time.sleep(1)
    o.no_dice("borro y apago")
    if "shutdown" in o.estado():
        o.falla("se ha apagado y no tenía que hacerlo")


def minutos(imagen):
    ranura = ranura_nueva(imagen)
    claves = hashlib.blake2b(b"pendrive:", key=llave_de(imagen), digest_size=64).digest()
    claro = chacha20(claves[:32], ranura[96:108], ranura[512:])
    assert claro[15458:15460] + claro[15792:] == bytes(len(claro) - 15458 - 332), "detrás del plazo tenía que haber ceros"
    assert claro[15460:15464] == b"CER3", "detrás del plazo va la cabecera de la otra copia"
    return struct.unpack("<H", claro[15456:15458])[0]


ISO = sys.argv[1] if len(sys.argv) > 1 else "falos.iso"
open("lapiz45.iso", "wb").write(lee(ISO))
assert SECRETO.encode() not in lee("sistema.bin"), "lo que se busca en la memoria ya está dentro del núcleo"

o = QuedaParado("pen45a", "lapiz45.iso")
o.espera("pendrive: nuevo")
o.orden("cerrojo")
o.orden(CLAVE)
o.orden(CLAVE)
o.espera("cerrojo.sis guardado", 1, 400)
o.espera("pendrive: copia 2, 0", 1, 400)
time.sleep(2)
assert minutos("lapiz45.iso") == 0, "sin tocarlo, el plazo no tiene que ir escrito"
o.orden("cerrojo apaga", 2)
o.en_pantalla("Si me quedo bloqueado 30 minutos y nadie entra, borro la memoria y apago.")
for malo in ("0", "4321", "pronto"):
    o.orden("cerrojo apaga " + malo, 1)
o.en_pantalla("Tienen que ser minutos, de 1 a 4320, o nunca: cerrojo apaga 10")
o.no_dice("cerrojo: se apaga a los")
o.orden("cerrojo apaga 1", 2)
o.espera("cerrojo: se apaga a los 1\n", 1, 60)
o.espera("pendrive: copia 4, 0")
assert minutos("lapiz45.iso") == 1, minutos("lapiz45.iso")
nueva = ranura_nueva("lapiz45.iso")
n = ranuras("lapiz45.iso").index(nueva)
relleno = chacha20(claves_pen(llave_de("lapiz45.iso"))[:32], b"r" * 11 + bytes([114 + n]), bytes(336))
assert nueva[424:512] == relleno[248:], "el plazo se ve en la cabecera, sin cifrar"
o.orden("mi clave del banco es " + SECRETO)
llave = llave_de("lapiz45.iso")
antes = o.volcado()
assert esta(antes, llave), "la prueba no encuentra la llave en la memoria"
assert se_lee(antes, SECRETO), "la prueba no encuentra lo escrito en la memoria"
del antes

o.orden("bloquea", 0)
desde = time.time()
time.sleep(5)
o.en_pantalla("Si nadie entra, me apago en ")
while time.time() < desde + 25:
    time.sleep(0.5)
o.orden("no es esta", 0)
tardo = se_apaga_solo(o, desde)
assert 50 < tardo < 120, "se ha apagado a los %.0f s" % tardo
o.espera("cerrojo: mala 1", 1, 5)
despues = o.volcado()
assert not esta(despues, llave), "la llave sigue en la memoria"
assert not se_lee(despues, SECRETO), "lo escrito sigue en la memoria"
del despues
o.pide("quit")
o.qemu.wait(20)
print("bloqueado y sin que entre nadie, con una contraseña mala por medio: apagado a los %.0f s" % tardo)

o = QuedaParado("pen45c", "lapiz45.iso")
o.abre()
o.espera("sello: ", 1, 400)
time.sleep(2)
o.orden("bloquea", 0)
desde = time.time()
time.sleep(10)
o.orden("", 1)
o.espera("modo invitado", 1, 30)
o.en_pantalla("Al acabar el plazo de quien bloqueó la pantalla, me apago igual.", " me apago en ")
tardo = se_apaga_solo(o, desde)
assert 50 < tardo < 90, "se ha apagado a los %.0f s" % tardo
o.pide("quit")
o.qemu.wait(20)
print("entrar de invitado no para el plazo")

o = QuedaParado("pen45d", "lapiz45.iso")
o.abre()
o.espera("sello: ", 1, 400)
time.sleep(2)
o.orden("bloquea", 0)
desde = time.time()
time.sleep(10)
o.orden(CLAVE)
o.espera("cerrojo: intento", 2)
time.sleep(5)
o.orden("invitado", 1)
o.espera("modo invitado", 1, 60)
while time.time() < desde + 80:
    time.sleep(1)
sigue_encendido(o)
o.pide("quit")
o.qemu.wait(20)
print("si entras tú y luego pasas a invitado, no queda plazo")

o = QuedaParado("pen45b", "lapiz45.iso")
o.espera("pendrive: cerrado")
time.sleep(80)
sigue_encendido(o)
print("recién arrancado, sin llave en la memoria, no se apaga")
o.orden(CLAVE)
o.espera("sello: ", 1, 400)
time.sleep(2)
o.orden("cerrojo apaga", 2)
o.en_pantalla("Si me quedo bloqueado 1 minuto y nadie entra, borro la memoria y apago.")
o.orden("bloquea", 0)
desde = time.time()
time.sleep(10)
o.orden(CLAVE)
o.espera("cerrojo: intento", 2)
time.sleep(25)
o.orden("cerrojo apaga nunca", 1)
o.espera("cerrojo: se apaga a los 65535", 1, 60)
while time.time() < desde + 80:
    time.sleep(1)
sigue_encendido(o)
print("si entras antes, no se apaga")
assert minutos("lapiz45.iso") == 65535, minutos("lapiz45.iso")
o.orden("bloquea", 0)
time.sleep(80)
sigue_encendido(o)
print("con cerrojo apaga nunca, tampoco")
o.orden(CLAVE)
o.espera("cerrojo: intento", 3)
time.sleep(25)
o.orden("cerrojo apaga 1", 1)
o.espera("cerrojo: se apaga a los 1\n", 1, 60)
o.orden("pendrive al quitarlo bloquea", 2)
o.espera("pendrive: al quitarlo bloquea")
o.pide("device_del pen", 0)
desde = time.time()
o.espera("pendrive: quitado, llave borrada", 1, 30)
tardo = se_apaga_solo(o, desde)
assert 50 < tardo < 120, "se ha apagado a los %.0f s" % tardo
o.pide("quit")
o.qemu.wait(20)
print(o.dicho())
if re.search(r"X  [A-Z]", o.dicho()):
    sys.exit("El plazo ha tumbado a FalOS")
print("bloqueado por quitar el pendrive, también se apaga")
print("todo bien")
