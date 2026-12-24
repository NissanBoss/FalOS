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
    for marca in (b"FALPEN", b"CER3", b"SEL1", b"REC1", b"PAN1", b"PAN2", b"MEN1", b"MAL1", b"BOR1", b"HOR1", b"COP1"):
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
IOMMU = ["-m", "1024", "-machine", "q35", "-device", "intel-iommu,intremap=on", "-device", "qemu-xhci,id=x"]
BIOS = []
UEFI = ["-drive", "if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd",
        "-drive", "if=pflash,format=raw,file=variables.fd"]
DIRECTO = ["-cpu", "max", "-kernel", "sistema.bin", "-initrd", "disco.img"]

class Ordenador:
    def __init__(self, nombre, imagen, *opciones):
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", *IOMMU, *opciones, "-display", "none",
             "-blockdev", "driver=raw,node-name=p,file.driver=file,file.filename=" + imagen,
             "-device", "usb-storage,bus=x.0,drive=p,id=pen",
             "-serial", "file:" + self.serie, "-monitor", "stdio", "-no-reboot"],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 1, 90)

    def pide(self, orden, pausa):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=1):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc"}.get(letra, letra), 0.15)
        self.pide("sendkey ret", pausa)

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

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def entra(self, clave):
        time.sleep(1)
        self.teclea(clave)

    def apaga(self):
        print(self.dicho())
        if re.search("X  [A-Z]", self.dicho()):
            self.falla("el pendrive ha tumbado a FalOS")
        self.pide("quit", 0.5)
        self.qemu.wait(20)

def lee(imagen):
    with open(imagen, "rb") as archivo:
        return archivo.read()

def copia(origen, destino, cambios=()):
    bytes_ = bytearray(lee(origen))
    for donde in cambios:
        bytes_[donde_guardado(bytes_) + 4096 + donde] ^= 1
    with open(destino, "wb") as archivo:
        archivo.write(bytes_)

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

def abre(ranura, clave):
    huella = hash_secret_raw(clave.encode(), ranura[16:32], 2, 19456, 1, 64, Type.ID)
    if huella[:32] != ranura[32:64]:
        return None
    llave = bytes(a ^ b for a, b in zip(huella[32:], ranura[64:96]))
    assert cabeza_clara(ranura, llave)[12:16] == b"CER3"
    claves = hashlib.blake2b(b"pendrive:", key=llave, digest_size=64).digest()
    firma = hashlib.blake2b(ranura[:108] + bytes(32) + ranura[140:], key=claves[32:], digest_size=32).digest()
    assert firma == ranura[108:140], "la firma no cuadra"
    claro = chacha20(claves[:32], ranura[96:108], ranura[512:])
    archivos = {}
    for i in range(0, 28 * 552, 552):
        if claro[i]:
            largo = claro[i + 32] * 256 + claro[i + 33]
            archivos[claro[i:i + 32].rstrip(b"\0").decode()] = claro[i + 40:i + 40 + largo]
    return archivos

def ranuras(imagen):
    todo = lee(imagen)
    donde = donde_guardado(todo) + 4096
    return [todo[donde + r * 16384:donde + (r + 1) * 16384] for r in (0, 1)]

fabrica = lee("falos.iso")
assert fabrica[donde_guardado(fabrica):donde_guardado(fabrica) + 987136] == bytes(987136), "guardado.img no sale a ceros"
copia("falos.iso", "lapiz.iso")
falos = Ordenador("pen_bios", "lapiz.iso", *BIOS)
falos.espera("pendrive: relleno de ruido, 0", 1, 300)
falos.espera("pendrive: nuevo")
time.sleep(2)
ruido = lee("lapiz.iso")
falos.teclea("lanza veces", 3)
falos.teclea("deja siempre 1")
falos.espera("veces guardó en la memoria: 2")
if lee("lapiz.iso") != ruido:
    falos.falla("ha escrito en el pendrive sin contraseña")
falos.teclea("cerrojo")
falos.teclea(CLAVE)
falos.teclea(CLAVE)
falos.espera("cerrojo.sis guardado", 1, 150)
falos.espera("pendrive: copia 2, 0")
time.sleep(2)
falos.teclea("lanza veces")
falos.espera("veces guardó en el pendrive: 2")
time.sleep(1)
falos.apaga()

original, escrito = lee("falos.iso"), lee("lapiz.iso")
donde = donde_guardado(original)
assert len(original) == len(escrito)
assert original[:donde] == escrito[:donde], "ha escrito fuera de su sitio"
assert ruido[donde:donde + 4096] == escrito[donde:donde + 4096], "poner contraseña ha tocado la página 0"
parece_ruido(escrito[donde:donde + 987136])
assert original[donde + 987136:] == escrito[donde + 987136:], "ha escrito fuera de su sitio"
for nombre in (b"veces.dat", b"permisos.sis", b"cerrojo.sis", b"llave.sis", CLAVE.encode()):
    assert escrito.count(nombre) == original.count(nombre), nombre
una, otra = [abre(r, CLAVE) for r in ranuras("lapiz.iso")]
assert set(una) == set(otra) == {"veces.dat", "permisos.sis"}, (una, otra)
assert una["veces.dat"] != otra["veces.dat"]
for r in ranuras("lapiz.iso"):
    assert abre(r, "larga y buenas") is None

falos = Ordenador("pen_uefi", "lapiz.iso", *UEFI)
falos.espera("pendrive: cerrado")
falos.entra("mala")
time.sleep(90)
if "abierto" in falos.dicho():
    falos.falla("ha abierto el pendrive con otra contraseña")
falos.teclea(CLAVE)
falos.espera("pendrive: abierto, archivos 2, copia 3", 1, 150)
time.sleep(1)
falos.teclea("lanza veces")
falos.espera("veces leyó de la memoria: 2")
falos.espera("pendrive: copia 4, 0")
falos.espera("veces guardó en el pendrive: 2")
if "pide permiso" in falos.dicho():
    falos.falla("no se acuerda del permiso para siempre")
falos.teclea("pendrive al quitarlo bloquea")
time.sleep(1)
falos.pide("device_del pen", 2)
falos.espera("pendrive: quitado, llave borrada")
falos.pide("device_add usb-storage,bus=x.0,drive=p,id=otra_vez", 2)
time.sleep(2)
falos.teclea(CLAVE)
falos.espera("pendrive: abierto, archivos 2, copia 4", 1, 150)
time.sleep(1)
falos.teclea("rompe usb")
falos.espera("usb: DMA parado por el IOMMU en 1048576")
falos.espera("usb reiniciado, y van 1")
time.sleep(4)
falos.teclea("para 1")
falos.teclea("para 2")
falos.teclea("lanza veces")
falos.espera("veces guardó en el pendrive: 2", 2)
time.sleep(1)
falos.apaga()
assert all(abre(r, CLAVE) for r in ranuras("lapiz.iso"))

numeros = [seq_de(r, llave_de("lapiz.iso")) for r in ranuras("lapiz.iso")]
assert sorted(numeros) == [4, 5], numeros
ultima = numeros.index(max(numeros))
copia("lapiz.iso", "una_tocada.iso", [ultima * 16384 + 9000])
falos = Ordenador("pen_una", "una_tocada.iso", *DIRECTO)
falos.entra(CLAVE)
falos.espera("pendrive: abierto, archivos 2, copia " + str(min(numeros)), 1, 150)
falos.apaga()

copia("lapiz.iso", "dos_tocadas.iso", [700, 16384 + 9000])
tocadas = lee("dos_tocadas.iso")
falos = Ordenador("pen_dos", "dos_tocadas.iso", *DIRECTO)
falos.entra(CLAVE)
falos.espera("pendrive: no cuadra", 1, 150)
time.sleep(1)
falos.teclea("lanza veces", 3)
falos.teclea("deja 1")
falos.espera("veces guardó en la memoria: 2")
ahora = lee("dos_tocadas.iso")
if ahora[:donde] + ahora[donde + 4096:] != tocadas[:donde] + tocadas[donde + 4096:]:
    falos.falla("ha escrito encima de un pendrive tocado")
falos.teclea("pendrive borra")
falos.espera("pendrive: borrado, 0")
falos.apaga()
borrado = lee("dos_tocadas.iso")
parece_ruido(borrado[donde:donde + 987136])
for r in (0, 1):
    assert borrado[donde + 4096 + r * 16384:donde + 4096 + (r + 1) * 16384] != tocadas[donde + 4096 + r * 16384:donde + 4096 + (r + 1) * 16384]
for k in range(9, 241):
    assert borrado[donde + k * 4096:donde + (k + 1) * 4096] != tocadas[donde + k * 4096:donde + (k + 1) * 4096], "pendrive borra ha dejado la página %d" % k
assert borrado[:donde] + borrado[donde + 987136:] == tocadas[:donde] + tocadas[donde + 987136:]

copia("lapiz.iso", "invitado.iso")
falos = Ordenador("pen_invitado", "invitado.iso", *DIRECTO)
time.sleep(1)
falos.teclea("")
falos.espera("modo invitado")
falos.teclea("lanza veces", 3)
falos.teclea("deja 1")
falos.espera("veces guardó en la memoria: 2")
falos.teclea("pendrive borra", 3)
falos.apaga()
assert lee("invitado.iso") == lee("lapiz.iso"), "el invitado ha escrito en el pendrive"

falos = Ordenador("pen_solo_leer", "lapiz.iso,read-only=on", *DIRECTO)
falos.entra(CLAVE)
falos.espera("cerrojo: no apunto", 1, 150)
if "pendrive: abierto" in falos.dicho():
    falos.falla("ha probado la contraseña sin poder apuntar el intento")
falos.teclea("")
falos.espera("modo invitado")
falos.apaga()
