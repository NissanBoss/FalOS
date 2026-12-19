import os, re, socket, struct, subprocess, sys, threading, time

DE_VERDAD = bytes.fromhex("020102030405")
CON = ["-device", "intel-iommu,intremap=on"]
TARJETA = ["-device", "e1000e,netdev=n1,id=tj,mac=" + DE_VERDAD.hex(":")]
GALLETA = bytes.fromhex("63825363")
TODOS = b"\xff" * 6

class Ordenador:
    def __init__(self, nombre, *opciones):
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-machine", "q35", "-cpu", "max", "-kernel", "sistema.bin",
             "-initrd", "disco.img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", *opciones],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=2):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot"}.get(letra, letra))
        self.pide("sendkey ret", pausa)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, veces=1, segundos=40):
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

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        print(self.dicho())
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("La red ha tumbado a FalOS")

def suma(trozo):
    if len(trozo) % 2:
        trozo += b"\0"
    total = sum(struct.unpack("!%dH" % (len(trozo) // 2), trozo))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return total

def ip(texto):
    return socket.inet_aton(texto)

def tramas(nombre):
    datos = open(nombre, "rb").read()
    i = 24
    while i < len(datos):
        cap = struct.unpack("<I", datos[i + 8:i + 12])[0]
        yield datos[i + 16:i + 16 + cap]
        i += 16 + cap

def opciones_de(bootp):
    assert bootp[236:240] == GALLETA
    salen, i = {}, 240
    while bootp[i] != 255:
        salen[bootp[i]] = bootp[i + 2:i + 2 + bootp[i + 1]]
        i += 2 + bootp[i + 1]
    return salen

def mira_lo_que_sale(salen):
    caras = set()
    for t in salen:
        assert DE_VERDAD not in t, "sale la dirección de fábrica"
        assert t[6] % 4 == 2, "esa dirección no es de las puestas a mano: " + t[6:12].hex()
        assert len(t) < 400, "una trama de %d bytes" % len(t)
        caras.add(t[6:12])
        if t[12:14] == b"\x08\x06":
            assert t[22:28] == t[6:12]
            continue
        assert t[12:14] == b"\x08\x00", t[12:14].hex()
        assert suma(t[14:34]) == 0xFFFF
        if t[23] == 1:
            continue
        assert t[23] == 17
        largo = struct.unpack("!H", t[38:40])[0]
        assert suma(t[26:34] + struct.pack("!BBH", 0, 17, largo) + t[34:34 + largo]) == 0xFFFF
        de, a = struct.unpack("!HH", t[34:38])
        if a == 67:
            bootp = t[42:]
            assert de == 68 and bootp[28:34] == t[6:12] and bootp[34:236] == bytes(202)
            quiere = opciones_de(bootp)
            assert set(quiere) <= {50, 53, 54, 55} and quiere[55] == bytes([1, 3, 6]), quiere
        else:
            assert a == 53 and b"\x08fal-lang\x03org\x00" in t
    return caras

def de_falos(nombre):
    return [t for t in tramas(nombre) if t[6:9] != b"\x52\x55\x0a"]

def usuario(nombre):
    return ["-netdev", "user,id=n1", *TARJETA, "-object", "filter-dump,id=f1,netdev=n1,file=" + nombre]

NE2000 = ["-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1,mac=" + DE_VERDAD.hex(":")]


def enviadas(o):
    return int(re.findall(r"enviadas (\d+)", o.dicho())[-1])


def en_orden(salen):
    caras = [t[6:12] for t in salen]
    k = caras.index(caras[-1])
    assert all(c == caras[0] for c in caras[:k]) and all(c == caras[-1] for c in caras[k:]), "se mezclan las dos caras"


o = Ordenador("red42a", *CON, *usuario("red42a.pcap"))
o.espera("red: intel 4")
o.teclea("red nueva")
o.espera("red: nueva")
o.teclea("ping")
o.espera("red: dirección 10.0.2.15")
o.espera("ping: 10.0.2.2 contesta 4")
o.teclea("red")
o.espera("red: intel, cable a 1000, enviadas ")
antes = enviadas(o)
o.teclea("red nueva")
o.espera("red: nueva", 2)
o.teclea("red", 5)
o.espera("red: intel, cable a 1000, enviadas ", 2)
if enviadas(o) != antes:
    o.falla("red nueva ha mandado algo")
o.teclea("ping")
o.espera("ping: 10.0.2.2 contesta 4", 2)
o.fuera()
ips = re.findall(r"red: dirección (\S+)", o.dicho())
assert len(ips) == 2 and ips[0] != ips[1], ips
salen = de_falos("red42a.pcap")
caras = mira_lo_que_sale(salen)
assert len(caras) == 2, caras
en_orden(salen)
print("con la Intel, red nueva cambia de cara y de IP sin mandar nada:", " y ".join(c.hex(":") for c in caras), ips)

o = Ordenador("red42b", *NE2000, "-object", "filter-dump,id=f1,netdev=n1,file=red42b.pcap")
o.espera("red: NE2000 en el puerto")
o.teclea("ping")
o.espera("ping: 10.0.2.2 contesta 4")
o.teclea("red nueva")
o.espera("red: nueva")
o.teclea("ping")
o.espera("ping: 10.0.2.2 contesta 4", 2)
o.fuera()
salen = de_falos("red42b.pcap")
caras = {t[6:12] for t in salen}
assert len(caras) == 2 and DE_VERDAD not in caras, caras
assert all(c[0] % 4 == 2 for c in caras), caras
assert all(DE_VERDAD not in t for t in salen), "sale la dirección de fábrica"
en_orden(salen)
print("con la NE2000, la de fábrica no sale nunca, y red nueva cambia de cara")
print("todo bien")
