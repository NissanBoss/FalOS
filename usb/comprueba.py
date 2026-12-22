import hashlib, os, struct, sys, zlib

SECTOR = 512
MIDE_GUARDADO = 987136
TROZO = 1 << 20


class Pendrive:
    def __init__(self, ruta):
        self.archivo = abre_en_windows(ruta) if ruta.startswith("\\\\.\\") else open(ruta, "rb", buffering=0)
        try:
            self.sectores = os.fstat(self.archivo.fileno()).st_size // SECTOR or None
        except OSError:
            self.sectores = None
        if self.sectores is None:
            try:
                self.sectores = self.archivo.seek(0, 2) // SECTOR or None
            except OSError:
                pass

    def lee(self, sector, cuantos):
        self.archivo.seek(sector * SECTOR)
        leido = b""
        while len(leido) < cuantos * SECTOR:
            pedazo = self.archivo.read(cuantos * SECTOR - len(leido))
            if not pedazo:
                sys.exit("No he podido leer entero el pendrive: se acaba en el sector %d." % (sector + len(leido) // SECTOR))
            leido += pedazo
        return leido


def abre_en_windows(ruta):
    import ctypes, msvcrt
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                                wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    mango = k32.CreateFileW(ruta, 0x80000000, 3, None, 3, 0, None)
    if mango in (None, wintypes.HANDLE(-1).value):
        sys.exit("Windows no me deja abrir %s (error %d). Abre PowerShell como administrador." % (ruta, ctypes.get_last_error()))
    return os.fdopen(msvcrt.open_osfhandle(mango, os.O_RDONLY), "rb", buffering=0)


def le32(b, i):
    return struct.unpack_from("<I", b, i)[0]


def busca(pen, extension, mide, nombre):
    for t in range(min((mide + 2047) // 2048, 16)):
        bloque = pen.lee((extension + t) * 4, 4)
        i = 0
        while i < 2014:
            largo = bloque[i]
            if largo < 34 or i + largo > 2048 or bloque[i + 32] > largo - 33:
                break
            suyo = bloque[i + 33:i + 33 + bloque[i + 32]]
            if suyo.split(b";")[0] == nombre:
                return le32(bloque, i + 2), le32(bloque, i + 10)
            i += largo
    sys.exit("Esto no es un pendrive de FalOS: no encuentro %s." % nombre.decode())


def entradas_gpt(pen):
    cabecera = pen.lee(1, 1)
    if cabecera[:8] != b"EFI PART":
        return None
    mide = le32(cabecera, 12)
    if not 92 <= mide <= 512 or zlib.crc32(cabecera[:16] + bytes(4) + cabecera[20:mide]) != le32(cabecera, 16):
        return None
    lba, cuantas, tam = le32(cabecera, 72), le32(cabecera, 80), le32(cabecera, 84)
    if cabecera[24:32] != struct.pack("<Q", 1):
        return None
    if le32(cabecera, 76) or tam not in (128, 256, 512) or cuantas > 256 or lba < 2:
        return None
    todas = pen.lee(lba, (cuantas * tam + 511) // 512)[:cuantas * tam]
    if zlib.crc32(todas) != le32(cabecera, 88):
        return None
    return [todas[i * tam:i * tam + 56] for i in range(cuantas) if any(todas[i * tam:i * tam + 16])]


def huella(ruta):
    pen = Pendrive(ruta)
    mbr = pen.lee(0, 1)
    ultimo = 0
    for p in range(4):
        base = 446 + p * 16
        if mbr[base + 4] not in (0, 0xEE):
            ultimo = max(ultimo, le32(mbr, base + 8) + le32(mbr, base + 12))
    pvd = pen.lee(64, 4)
    if pvd[:6] != b"\1CD001":
        sys.exit("Esto no es un pendrive de FalOS: no tiene sistema de archivos ISO 9660.")
    gpt = entradas_gpt(pen)
    ultimo = max(ultimo, le32(pvd, 80) * 4)
    if pen.sectores:
        ultimo = min(ultimo, pen.sectores)
    carpeta = busca(pen, le32(pvd, 158), le32(pvd, 166), b"BOOT")
    donde = busca(pen, *carpeta, b"GUARDADO.IMG")[0] * 4
    salta = MIDE_GUARDADO // SECTOR
    if donde == 0 or donde + salta > ultimo:
        salta = 0
    tramos = [(0, donde), (donde + salta, ultimo)] if salta else [(0, ultimo)]
    h = hashlib.blake2b(digest_size=32)
    if gpt is not None and ultimo > 64 and (donde == 0 or donde >= 64):
        for entrada in gpt:
            h.update(entrada + bytes(72))
        tramos = [(0, 1)] + [(max(a, 64), b) for a, b in tramos if b > 64]
    for sector, acaba in tramos:
        while sector < acaba:
            cuantos = min(TROZO // SECTOR, acaba - sector)
            h.update(pen.lee(sector, cuantos))
            sector += cuantos
    return h.hexdigest()


if len(sys.argv) not in (2, 3):
    sys.exit("""Uso: python comprueba.py PENDRIVE [HUELLA]

Calcula la huella del FalOS que hay en un pendrive, la misma que FalOS
apunta y comprueba cada vez que lo abres con tu contraseña. PENDRIVE es el
aparato (/dev/sdb, /dev/disk4, \\\\.\\PhysicalDrive1) o una imagen. HUELLA
es la que quieres que tenga: los 64 caracteres, o el huella.txt de la
publicación del día en GitHub.""")

vista = huella(sys.argv[1])
print(vista)
if len(sys.argv) == 3:
    esperada = sys.argv[2]
    if os.path.exists(esperada):
        esperada = open(esperada, encoding="ascii").read().split()[0]
    if esperada.lower() == vista:
        print("Es el mismo FalOS.")
    else:
        sys.exit("NO es el mismo FalOS: alguien lo ha cambiado, o es de otro día.")
