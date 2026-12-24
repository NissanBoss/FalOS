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
            sys.exit("Programar en el pendrive ha tumbado a FalOS")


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


ISO = sys.argv[1] if len(sys.argv) > 1 else "falos.iso"
todo, donde = guardado(ISO)
assert todo[donde:donde + MIDE_GUARDADO] == bytes(MIDE_GUARDADO), "guardado.img no sale a ceros"
assert len(zona(ISO)) == 232 * PAGINA and zona(ISO) == bytes(232 * PAGINA)
open("lapiz27.iso", "wb").write(lee(ISO))

o = Ordenador("pen27a", "lapiz27.iso")
o.espera("pendrive: nuevo")
ruido = lee("lapiz27.iso")
o.compila('escribe "sin contraseña"', "nada")
o.espera("estreno: nada")
time.sleep(2)
o.no_dice("pide permiso para guardar nada")
o.orden("teclado 1", 0.5)
o.en_pantalla("solo en memoria")
o.deja_fal()
o.en_pantalla("sin contraseña no escribo en el", "pendrive. Si le pones una con cerrojo")
if lee("lapiz27.iso") != ruido:
    o.falla("ha escrito en el pendrive sin contraseña")
o.orden("cerrojo")
o.orden(CLAVE)
o.orden(CLAVE)
o.espera("cerrojo.sis guardado", 1, 150)
o.espera("pendrive: copia 2, 0")
time.sleep(2)
o.compila(CUENTAS, "cuentas")
o.espera("fal pide permiso para guardar cuentas")
o.en_pantalla("fal quiere guardar cuentas en el pendrive, cifrado:", "Si le dejas: deja 1. Si no: niega 1.")
o.orden("deja 1")
o.espera("cuentas guardado en el pendrive: ")
o.orden("teclado 1", 0.5)
o.en_pantalla("bytes, guardado y cifrado.")
o.deja_fal()
o.orden("programas", 2)
o.en_pantalla("bytes, de fal, guardado y cifrado", "bytes, de fal, solo en memoria")
o.orden("registro", 2)
o.en_pantalla("se guardó en el pendrive, cifrado y con código:")
o.fuera()

fuera_de_su_sitio(ISO, "lapiz27.iso")
todo = lee("lapiz27.iso")
for claro in (b"funcion doble con n", b"devuelve n por 2", "año y canción".encode("cp437"), b"sin contrase"):
    assert todo.count(claro) == lee(ISO).count(claro), claro
nombre, autor, fuente = abre_hecho("lapiz27.iso", 1)
assert (nombre, autor) == (b"cuentas", b"fal"), (nombre, autor)
assert fuente.decode("cp437").strip() == CUENTAS.strip(), fuente
z = zona("lapiz27.iso")
parece_ruido(z)
assert abiertos("lapiz27.iso") == [1], "nada no debía ir al pendrive"
print("abierto desde fuera: cuentas, de fal,", len(fuente), "bytes de código")

o = Ordenador("pen27b", "lapiz27.iso")
o.abre()
o.espera("hecho vuelve: cuentas")
o.no_dice("hecho vuelve: nada", "hecho tocado")
o.en_pantalla("Han vuelto del pendrive 1 programa que hiciste aquí.")
o.orden("lanza cuentas", 3)
o.espera("hecho aqui: cuentas")
o.en_pantalla("año y canción")
o.orden("para 1")
o.orden("lanza fal")
o.orden("teclado 1", 0.5)
o.pide("sendkey end", 0.5)
o.escribe("cuentas")
o.pide("sendkey ret", 1)
o.en_pantalla("funcion doble con n", "Abierto.")
o.deja_fal()
o.fuera()
fuera_de_su_sitio(ISO, "lapiz27.iso")

bueno = bytearray(lee("lapiz27.iso"))
donde = donde_guardado(bueno) + 9 * PAGINA + 29 * PAGINA + PAGINA + 300
tocado = bytearray(bueno)
tocado[donde] ^= 1
open("tocado27.iso", "wb").write(tocado)
o = Ordenador("pen27c", "tocado27.iso")
o.abre()
o.espera("hecho tocado: hueco 2")
o.no_dice("hecho vuelve")
o.en_pantalla("Un programa guardado no cuadra: alguien ha tocado el pendrive. No lo cargo.")
o.fuera()

o = Ordenador("pen27d", "lapiz27.iso")
o.espera("pendrive: cerrado")
time.sleep(1)
o.orden("")
o.espera("modo invitado")
o.orden("lanza cuentas", 2)
o.no_dice("hecho aqui: cuentas", "hecho vuelve")
o.orden("olvida cuentas", 2)
o.orden("pendrive borra", 3)
o.fuera()
assert lee("lapiz27.iso") == bueno, "el invitado ha tocado el pendrive"

previo = zona("lapiz27.iso")
o = Ordenador("pen27e", "lapiz27.iso")
o.abre()
o.espera("hecho vuelve: cuentas")
o.orden("olvida cuentas", 3)
o.espera("cuentas olvidado con su codigo")
o.en_pantalla("He borrado cuentas y su código:", "En el pendrive solo queda ruido.")
o.compila(CUENTAS, "otra")
o.espera("fal pide permiso para guardar otra")
o.orden("deja 1")
o.espera("otra guardado en el pendrive: ")
o.deja_fal()
o.fuera()
z = zona("lapiz27.iso")
assert abiertos("lapiz27.iso") == [0]
assert abre_hecho("lapiz27.iso", 0)[0] == b"otra"
for k in range(58):
    assert z[k * PAGINA:(k + 1) * PAGINA] != previo[k * PAGINA:(k + 1) * PAGINA], "la página %d de los huecos 1 y 2 no ha cambiado" % k
print("al guardar otra y olvidar cuentas cambian las 29 páginas de los dos huecos, no solo las que ocupan")

repuesto = bytearray(lee("lapiz27.iso"))
hueco_2 = donde_guardado(repuesto) + 9 * PAGINA + 29 * PAGINA
repuesto[hueco_2:hueco_2 + 29 * PAGINA] = bueno[hueco_2:hueco_2 + 29 * PAGINA]
open("repuesto27.iso", "wb").write(repuesto)
o = Ordenador("pen27g", "repuesto27.iso")
o.abre()
o.espera("hecho vuelve: otra")
o.espera("hecho tocado: hueco 2")
o.no_dice("hecho vuelve: cuentas")
o.fuera()
print("el hueco de cuentas, repuesto tal como estaba antes de olvidarlo, no vuelve")

antes = zona("lapiz27.iso")
o = Ordenador("pen27f", "lapiz27.iso")
o.abre()
o.espera("hecho vuelve: otra")
o.orden("pendrive borra", 3)
o.espera("pendrive: borrado, 0", 1, 240)
o.en_pantalla("Borrado: donde estaban las dos copias ahora hay ruido al azar, y donde")
o.fuera()
todo, donde = guardado("lapiz27.iso")
parece_ruido(todo[donde:donde + 9 * PAGINA])
despues = zona("lapiz27.iso")
parece_ruido(despues)
for k in range(232):
    assert despues[k * PAGINA:(k + 1) * PAGINA] != antes[k * PAGINA:(k + 1) * PAGINA], "pendrive borra ha dejado la página %d de los huecos" % k
fuera_de_su_sitio(ISO, "lapiz27.iso")
print("todo bien")
