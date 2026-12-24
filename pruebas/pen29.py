import hashlib, os, re, struct, subprocess, sys, time, zlib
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
            sys.exit("Comprobar el FalOS del pendrive lo ha tumbado")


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




def huella_de(imagen):
    salida = subprocess.run([sys.executable, "usb/comprueba.py", imagen], capture_output=True, text=True)
    return salida.stdout.split()[0] if salida.stdout else salida.stderr


def sello_de(imagen):
    claro = cabeza_clara(ranura_nueva(imagen), llave_de(imagen))
    assert claro[140:144] == b"SEL1", claro[136:150]
    return claro[144:176].hex()


def dice_sello(o, como):
    o.espera("sello: " + como, 1, 400)
    linea = [l for l in o.dicho().splitlines() if l.startswith("sello: " + como)][-1]
    return linea.split()[-1]



def gpt_de(imagen):
    c = imagen[512:1024]
    if c[:8] != b"EFI PART":
        return None
    lba, n, tam = struct.unpack_from("<QII", c, 72)
    return lba, imagen[lba * 512:lba * 512 + n * tam]


def escribe_gpt(imagen, lba, entradas, alterna):
    for s in range(1, 64):
        imagen[s * 512:(s + 1) * 512] = bytes(512)
    c = bytearray(512)
    c[0:8] = b"EFI PART"
    struct.pack_into("<III", c, 8, 0x10000, 92, 0)
    struct.pack_into("<QQQQ", c, 24, 1, alterna, 64, alterna - 33)
    c[56:72] = bytes(range(16))
    struct.pack_into("<QIII", c, 72, lba, len(entradas) // 128, 128, zlib.crc32(entradas))
    struct.pack_into("<I", c, 16, zlib.crc32(bytes(c[:92])))
    imagen[512:1024] = c
    imagen[lba * 512:lba * 512 + len(entradas)] = entradas


def pon_gpt(imagen):
    total = len(imagen) // 512
    imagen[446:462] = bytes([0, 0, 2, 0, 0xEE, 0, 0, 0]) + struct.pack("<II", 1, total - 1)
    imagen[510:512] = b"\x55\xaa"
    entradas = bytearray(176 * 128)
    entradas[0:16] = bytes.fromhex("a2a0d0ebe5b9334487c068b6b72699c7")
    struct.pack_into("<QQ", entradas, 32, 64, 283)
    entradas[128:144] = bytes.fromhex("28732ac11ff8d211ba4b00a0c93ec93b")
    struct.pack_into("<QQ", entradas, 160, 284, total - 1)
    escribe_gpt(imagen, 20, bytes(entradas), total - 1)
    for s in (4, 8, 12, 16):
        imagen[s * 512:s * 512 + 6] = b"PM\0\0\0\4"


def como_windows(imagen):
    lba, entradas = gpt_de(imagen)
    escribe_gpt(imagen, 2, entradas, 486215537)


def guarda(nombre, imagen):
    with open(nombre, "wb") as archivo:
        archivo.write(imagen)


ISO = sys.argv[1] if len(sys.argv) > 1 else "falos.iso"
base = bytearray(lee(ISO))
if gpt_de(base) is None:
    pon_gpt(base)
assert gpt_de(base)[0] == 20, "la imagen no lleva la GPT donde la deja xorriso"
guarda("base29.iso", base)
original = huella_de("base29.iso")
windows = bytearray(base)
como_windows(windows)
assert windows[512:1024] != base[512:1024] and windows[1024:1536] != base[1024:1536]
guarda("lapiz29.iso", windows)
assert huella_de("lapiz29.iso") == original, "reescribir la GPT como Windows cambia la huella"
print("la GPT reescrita como Windows da la misma huella:", original)

o = Ordenador("pen29a", "lapiz29.iso")
o.espera("pendrive: nuevo")
o.orden("cerrojo")
o.orden(CLAVE)
o.orden(CLAVE)
o.espera("cerrojo.sis guardado", 1, 400)
assert dice_sello(o, "puesto") == original, "FalOS no cuenta la GPT como comprueba.py"
o.espera("pendrive: copia 2, 0")
o.fuera()
sellado = bytearray(lee("lapiz29.iso"))

rota = bytearray(sellado)
rota[512 + 40] ^= 1
guarda("lapiz29.iso", rota)
mala = huella_de("lapiz29.iso")
assert mala != original
o = Ordenador("pen29b", "lapiz29.iso")
o.abre()
assert dice_sello(o, "cambiado") == mala, "una GPT rota no se cuenta igual dentro que fuera"
o.fuera()

sin_leer = bytearray(sellado)
struct.pack_into("<Q", sin_leer, 512 + 24, 2)
sin_leer[512 + 16:512 + 20] = bytes(4)
struct.pack_into("<I", sin_leer, 512 + 16, zlib.crc32(sin_leer[512:512 + 92]))
guarda("lapiz29.iso", sin_leer)
ajena = huella_de("lapiz29.iso")
assert ajena not in (original, mala), "da por buena una GPT que el ordenador rechaza al arrancar"
o = Ordenador("pen29e", "lapiz29.iso")
o.abre()
assert dice_sello(o, "cambiado") == ajena, "una GPT de otro sector no se cuenta igual dentro que fuera"
o.fuera()

movida = bytearray(sellado)
lba, entradas = gpt_de(movida)
entradas = bytearray(entradas)
struct.pack_into("<Q", entradas, 128 + 32, 285)
escribe_gpt(movida, lba, bytes(entradas), 486215537)
guarda("lapiz29.iso", movida)
otra = huella_de("lapiz29.iso")
assert otra not in (original, mala), "mover una partición no cambia la huella"
o = Ordenador("pen29c", "lapiz29.iso")
o.abre()
assert dice_sello(o, "cambiado") == otra
o.fuera()

guarda("lapiz29.iso", sellado)
o = Ordenador("pen29d", "lapiz29.iso")
o.abre()
assert dice_sello(o, "igual") == original
o.orden("reinicia")
try:
    o.qemu.wait(60)
except subprocess.TimeoutExpired:
    o.falla("reinicia no ha reiniciado")
print("reinicia reinicia")
print("todo bien")
