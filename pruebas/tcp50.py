import os, re, socket, struct, subprocess, sys, threading, time

PUERTO = 8050
CLAVE = "larga y buena"


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "sistema.bin",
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

    def en_pantalla(self, *frases):
        time.sleep(1.5)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 3)
        memoria = open(self.nombre + ".mem", "rb").read()
        for frase in frases:
            patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
            if not re.search(patron, memoria, re.S):
                self.falla("no está en la pantalla: " + frase)

    def exige(self, cumple, por_que):
        if not cumple:
            self.falla(por_que)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        print(self.dicho())
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("TCP abierto ha tumbado a FalOS")


def patron(n):
    return bytes((i * 7 + 3) % 256 for i in range(n))


def suma(trozo):
    return sum(b * (j + 1) for j, b in enumerate(trozo)) % 65521


def suma_ip(trozo):
    if len(trozo) % 2:
        trozo += b"\0"
    total = sum(struct.unpack("!%dH" % (len(trozo) // 2), trozo))
    while total > 65535:
        total = (total & 65535) + (total >> 16)
    return total


visto = []


def lee(conexion, cuantos):
    llegado = b""
    while len(llegado) < cuantos:
        trozo = conexion.recv(65536)
        if not trozo:
            break
        llegado += trozo
    return llegado


def como_acaba(conexion):
    try:
        return "fin" if conexion.recv(65536) == b"" else "datos"
    except OSError as e:
        return type(e).__name__


def sirve(escucha):
    conexion, _ = escucha.accept()
    conexion.settimeout(60)
    todo = patron(70000)
    saludo = lee(conexion, 4)
    for i in range(0, 40000, 7000):
        conexion.sendall(todo[i:min(i + 7000, 40000)])
        time.sleep(0.3)
    otra = lee(conexion, 4)
    conexion.sendall(todo[40000:])
    conexion.shutdown(socket.SHUT_WR)
    visto.append((saludo, otra, como_acaba(conexion)))
    conexion.close()
    for _ in range(2):
        conexion, _ = escucha.accept()
        conexion.settimeout(300)
        saludo = lee(conexion, 4)
        conexion.sendall(patron(5000))
        visto.append((saludo, b"", como_acaba(conexion)))
        conexion.close()


def tramas(nombre):
    datos = open(nombre, "rb").read()
    i = 24
    while i < len(datos):
        cap = struct.unpack("<I", datos[i + 8:i + 12])[0]
        yield datos[i + 16:i + 16 + cap]
        i += 16 + cap


def espera_visto(o, cuantos):
    hasta = time.time() + 30
    while len(visto) < cuantos and time.time() < hasta:
        time.sleep(0.2)
    o.exige(len(visto) == cuantos, "el servidor ha visto acabar %d conexiones, no %d" % (len(visto), cuantos))
    return visto[-1]


def salen_de(nombre):
    return [t for t in tramas(nombre) if t[6:9] != b"\x52\x55\x0a"]


escucha = socket.socket()
escucha.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
escucha.bind(("127.0.0.1", PUERTO))
escucha.listen(1)
threading.Thread(target=sirve, args=(escucha,), daemon=True).start()

TARJETA = ["-device", "ne2k_pci,netdev=n1"]
if "intel" in sys.argv:
    TARJETA = ["-machine", "q35,kernel-irqchip=split", "-device", "intel-iommu,intremap=on",
               "-device", "e1000e,netdev=n1"]

o = Ordenador("tcp50", "-netdev", "user,id=n1", *TARJETA,
              "-object", "filter-dump,id=f1,netdev=n1,file=tcp50.pcap")
o.teclea("cerrojo")
o.teclea(CLAVE)
o.teclea(CLAVE)
o.espera("cerrojo.sis guardado", 1, 200)
o.teclea("limpia")

o.teclea("lanza charla", 3)
o.espera("charla pide permiso para conectarse")
o.en_pantalla("charla quiere conectarse a 10.0.2.2 por TCP, puerto 8050.",
              "Mandaría 4 bytes, y luego lo que quiera mientras siga abierta.")
o.teclea("deja 1")
o.espera("charla abrió una conexión")
o.espera("charla cerró la conexión: 70000", 1, 60)
o.en_pantalla("van 40000, y pido mas", "llegan 70000", "suma %d" % suma(patron(70000)), "y otra vez: -25")
o.exige(espera_visto(o, 1) == (b"hola", b"otra", "fin"), "la conversación no salió bien: %r" % (visto[0],))
print("una conexión abierta trae 70.000 bytes, manda dos veces y se cierra con FIN")

o.teclea("limpia")
o.teclea("lanza charla", 3)
o.espera("charla pide permiso para conectarse", 2)
o.teclea("deja 2")
o.espera("charla abrió una conexión", 2)
time.sleep(12)
o.en_pantalla("charla habla con 10.0.2.2")
o.teclea("ping")
o.espera("ping: 10.0.2.2 contesta 4")
o.exige(len(visto) == 1, "la conexión tenía que seguir abierta")
print("con la conexión abierta y callada, la consola atiende y el ping sale")

o.teclea("bloquea")
o.espera("charla se queda sin conexión: 5000")
espera_visto(o, 2)
time.sleep(2)
antes = len(salen_de("tcp50.pcap"))
time.sleep(8)
o.exige(len(salen_de("tcp50.pcap")) == antes, "bloqueado, ha salido algo")
o.teclea(CLAVE)
o.espera("cerrojo: huellas")
time.sleep(3)
o.en_pantalla("se corta: -24")
o.teclea("registro")
o.en_pantalla("le corté la conexión con 10.0.2.2:8050")
print("al bloquear la corta con RST, bloqueado no sale nada, y el registro lo cuenta")

o.teclea("limpia")
o.teclea("lanza charla", 3)
o.espera("charla pide permiso para conectarse", 3)
o.teclea("deja 3")
o.espera("charla abrió una conexión", 3)
time.sleep(2)
o.teclea("para 3")
o.espera("charla se queda sin conexión: 5000", 2)
espera_visto(o, 3)
time.sleep(2)
o.fuera()
print("cerrar el programa cierra su conexión")

cortes = {}
for t in salen_de("tcp50.pcap"):
    if t[12:14] != b"\x08\x00" or t[23] != 6:
        continue
    assert suma_ip(t[14:34]) == 65535, "suma de la cabecera IP mal"
    largo = struct.unpack("!H", t[16:18])[0] - 20
    assert suma_ip(t[26:34] + struct.pack("!BBH", 0, 6, largo) + t[34:34 + largo]) == 65535, "suma de TCP mal"
    assert t[30:34] == bytes([10, 0, 2, 2]) and t[36:38] == struct.pack("!H", PUERTO), "TCP a otro sitio"
    cortes.setdefault(t[34:36], []).append(t[47] & 5)
finales = [senales[-1] & 4 for senales in cortes.values()]
assert finales == [0, 4, 4], "cómo acaba cada conexión: %r" % finales
print("todo bien")
