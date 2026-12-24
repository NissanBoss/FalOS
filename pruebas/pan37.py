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
    o.espera("cerrojo: mala %d" % n, 1, 400)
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



def no_en_pantalla(o, frase):
    o.pide("pmemsave 0 134217728 %s.mem" % o.nombre, 3)
    memoria = lee(o.nombre + ".mem")
    patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
    if re.search(patron, memoria, re.S):
        o.falla("sigue en la pantalla: " + frase)


PANICO = "me obligan"
PANICO2 = "otra de panico"


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def argon(clave, sal):
    return hash_secret_raw(clave.encode(), sal, 2, 19456, 1, 64, Type.ID)


def con_marca(imagen):
    return ranuras(imagen)


def relleno(llave, n):
    return chacha20(claves_pen(llave)[:32], b"r" * 11 + bytes([114 + n]), bytes(336))


def llave_vacia(ranura, panico, normal):
    b = ranura[260:424]
    hp = argon(panico, b[4:20])
    assert hp[:32] == b[20:52], "la huella de la de pánico no cuadra"
    vacia = xor(hp[32:], b[52:84])
    hn = argon(normal, b[84:100])
    assert hn[:32] == b[100:132], "la huella de la normal para después no cuadra"
    assert xor(hn[32:], b[132:164]) == vacia, "la normal no abre la llave vacía"
    return vacia


def vacio_despues(imagen, panico, vacia):
    for n, r in enumerate(con_marca(imagen)):
        claro = cabeza_clara(r, vacia)
        assert claro[176:180] == bytes(4) and r[180:260] == relleno(vacia, n)[4:84], "el código de recuperación sigue en el pendrive"
        assert claro[260:264] == b"PAN2" and r[344:424] == relleno(vacia, n)[168:248], claro[260:264]
        h = argon(CLAVE, r[16:32])
        assert h[:32] == r[32:64], "la normal ya no entra"
        assert xor(h[32:], r[64:96]) == vacia, "la normal abre otra llave que la vacía"
        hp = argon(panico, r[264:280])
        assert hp[:32] == r[280:312] and xor(hp[32:], r[312:344]) == vacia
        claves = hashlib.blake2b(b"pendrive:", key=vacia, digest_size=64).digest()
        carga = chacha20(claves[:32], r[96:108], r[512:])
        assert carga[:15460] + carga[15792:] == bytes(16384 - 512 - 332), "queda algo guardado"
        otra = con_marca(imagen)[1 - n]
        assert carga[15460:15544] == b"CER3" + otra[16:96], "la copia no lleva la cabecera de la otra"
        assert otra[16:96] != r[16:96], "las dos copias llevan la misma sal"
    assert len(con_marca(imagen)) == 2
    parece_ruido(zona(imagen))
    assert abiertos(imagen, vacia) == [], "quedan programas en el pendrive"


def ultima_entrada(o):
    return o.dicho().split("cerrojo: panico, ")[-1]


ISO = sys.argv[1] if len(sys.argv) > 1 else "falos.iso"
open("lapiz37.iso", "wb").write(lee(ISO))

o = Ordenador("pan37a", "lapiz37.iso")
o.espera("pendrive: nuevo")
o.orden("cerrojo")
o.orden(CLAVE)
o.orden(CLAVE)
o.espera("cerrojo.sis guardado", 1, 400)
o.espera("pendrive: copia 2, 0")
time.sleep(2)
o.compila(CUENTAS, "cuentas")
o.espera("fal pide permiso para guardar cuentas")
o.orden("deja siempre 1")
o.espera("cuentas guardado en el pendrive: ")
o.deja_fal()
time.sleep(2)
o.orden("cerrojo codigo")
o.orden(CLAVE, 3)
o.espera("cerrojo: codigo hecho", 1, 400)
time.sleep(2)
o.orden("cerrojo apaga 10", 2)
o.espera("cerrojo: se apaga a los 10", 1, 400)
o.orden("limpia")
o.orden("cerrojo panico")
o.orden(CLAVE, 3)
o.espera("cerrojo: la de ahora", 2, 400)
o.orden(CLAVE)
o.orden(CLAVE, 2)
o.en_pantalla("Tiene que ser otra, no la tuya. No cambio nada.")
o.orden("cerrojo panico")
o.orden(CLAVE, 3)
o.espera("cerrojo: la de ahora", 3, 400)
o.orden(PANICO)
o.orden(PANICO)
o.espera("cerrojo: panico puesta", 1, 400)
time.sleep(2)
real = llave_de("lapiz37.iso")
for r in ranuras("lapiz37.iso"):
    claro = cabeza_clara(r, real)
    assert claro[176:180] == b"REC1" and claro[260:264] == b"PAN1", (claro[176:180], claro[260:264])
parece_ruido(lee("lapiz37.iso")[donde_guardado(lee("lapiz37.iso")):][:9 * PAGINA])
vacias = {llave_vacia(r, PANICO, CLAVE) for r in con_marca("lapiz37.iso")}
assert len(vacias) == 1 and real not in vacias
vacia = vacias.pop()
nombre, autor, fuente = abre_hecho("lapiz37.iso", 0)
assert nombre == b"cuentas", nombre
print("la de pánico va en el pendrive, y con ella no se saca la llave de verdad")

o.orden("lanza cuentas", 3)
o.espera("hecho aqui: cuentas")
o.orden("limpia")
o.orden("lanza serpiente", 3)
o.orden("bloquea", 2)
n = o.dicho().count("cerrojo: huellas ")
mala(o, "no es esta", 1)
o.espera("cerrojo: huellas ", n + 1, 400)
time.sleep(2)
o.orden(CLAVE, 3)
o.espera("cerrojo: huellas ", n + 2, 400)
time.sleep(3)
o.orden("bloquea", 2)
o.orden(PANICO, 3)
o.espera("cerrojo: panico, 0", 1, 400)
huellas = re.findall(r"cerrojo: huellas (\d+)", o.dicho())[n:]
assert huellas == ["2", "2", "2"], "una mala, la tuya y la de pánico no cuestan lo mismo: %s" % huellas
time.sleep(3)
o.en_pantalla("Escribe ayuda para ver lo que sé hacer, o reto si quieres romperme.")
if "permisos.sis leido" in ultima_entrada(o):
    o.falla("tras la de pánico sigue la lista de permisos")
o.pulsa("up")
time.sleep(1.5)
no_en_pantalla(o, "bloquea")
o.pulsa("ret")
o.orden("lanza cuentas", 3)
if o.dicho().count("hecho aqui: cuentas") != 1:
    o.falla("tras la de pánico sigue el programa hecho aquí")
o.orden("limpia")
o.orden("registro", 2)
no_en_pantalla(o, "sacaste un código de recuperación")
vacio_despues("lapiz37.iso", PANICO, vacia)
o.fuera()
print("con la de pánico entra, y no queda nada: ni el programa, ni los permisos, ni el registro, ni el código")

o = Ordenador("pan37b", "lapiz37.iso")
o.espera("pendrive: cerrado")
time.sleep(1)
o.orden(CLAVE, 3)
o.espera("pendrive: abierto, archivos 0", 1, 400)
arranque = re.findall(r"cerrojo: huellas (\d+)", o.dicho())[0]
o.espera("sello: ", 1, 400)
o.no_dice("hecho vuelve: cuentas", "permisos.sis leido")
time.sleep(2)
o.orden("bloquea", 2)
o.orden(PANICO, 3)
time.sleep(50)
antes = o.dicho().count("dma: ")
o.orden("dma", 2)
o.espera("dma: ", antes + 1, 60)
o.no_dice("cerrojo: panico, ")
print("después, la tuya y la de pánico abren el FalOS vacío")

o.orden("cerrojo panico")
o.orden(CLAVE, 3)
o.espera("cerrojo: la de ahora", 1, 400)
o.orden(PANICO2)
o.orden(PANICO2)
o.espera("cerrojo: panico puesta", 1, 400)
time.sleep(2)
otra = {llave_vacia(r, PANICO2, CLAVE) for r in con_marca("lapiz37.iso")}.pop()
apaga_de_golpe(o)

o = Ordenador("pan37c", "lapiz37.iso")
o.espera("pendrive: cerrado")
time.sleep(1)
o.orden(PANICO2, 3)
o.espera("cerrojo: panico, 0", 1, 400)
assert re.findall(r"cerrojo: huellas (\d+)", o.dicho())[0] == arranque, "al arrancar, la de pánico no cuesta lo mismo que la tuya"
time.sleep(3)
o.en_pantalla("Escribe ayuda para ver lo que sé hacer, o reto si quieres romperme.")
o.orden("dma", 2)
o.espera("dma: ")
o.fuera()
vacio_despues("lapiz37.iso", PANICO2, otra)
fuera_de_su_sitio(ISO, "lapiz37.iso")
print("al arrancar, la de pánico también borra y entra")
print("todo bien")
