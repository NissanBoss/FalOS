import os, re, socket, struct, subprocess, sys, threading, time

PUERTO = 8049
MANDA = 2000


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
            sys.exit("TCP ha tumbado a FalOS")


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


esperado = b"dame" + bytes(((i - 7) * 5 + 1) % 256 for i in range(11, 7 + MANDA))
assert len(esperado) == MANDA
visto = []


def sirve(escucha, cuantos):
    for n in cuantos:
        conexion, _ = escucha.accept()
        conexion.settimeout(20)
        llegado = b""
        while len(llegado) < MANDA:
            trozo = conexion.recv(65536)
            if not trozo:
                break
            llegado += trozo
        try:
            conexion.sendall(patron(n))
            conexion.shutdown(socket.SHUT_WR)
            cierre = "fin" if conexion.recv(65536) == b"" else "datos"
        except OSError as e:
            cierre = type(e).__name__
        visto.append((llegado, cierre))
        conexion.close()


escucha = socket.socket()
escucha.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
escucha.bind(("127.0.0.1", PUERTO))
escucha.listen(1)
hilo = threading.Thread(target=sirve, args=(escucha, (3000, 6000)), daemon=True)
hilo.start()

o = Ordenador("tcp49", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1",
              "-object", "filter-dump,id=f1,netdev=n1,file=tcp49.pcap")
o.teclea("lanza trae", 3)
o.espera("trae pide permiso para conectarse")
o.en_pantalla("trae quiere conectarse a 10.0.2.2 por TCP, puerto 8049.", "Mandaría 2000 bytes.")
o.teclea("deja 1")
o.espera("trae habló con la red: ", 1, 60)
o.exige("trae habló con la red: 3000" in o.dicho(), o.dicho()[-300:])
o.en_pantalla("llegan 3000", "suma %d" % suma(patron(3000)))
hilo.join(30)
o.exige(visto, "el servidor no vio a nadie")
o.exige(visto[0][0] == esperado, "lo que mandó FalOS no llega entero: %d bytes" % len(visto[0][0]))
o.exige(visto[0][1] == "fin", "FalOS no cerró con FIN: %s" % visto[0][1])

o.teclea("lanza trae", 3)
o.espera("trae pide permiso para conectarse", 2)
o.teclea("deja 2")
o.espera("trae habló con la red: ", 2, 60)
o.exige("trae habló con la red: 4096" in o.dicho(), "con más de lo que cabe en la mesa no se queda con 4096")
o.en_pantalla("suma %d" % suma(patron(4096)))
hilo.join(30)
o.exige(len(visto) == 2 and visto[1][0] == esperado, "la segunda vez lo que mandó FalOS no llega entero")

escucha.close()
time.sleep(1)
o.teclea("lanza trae", 3)
o.espera("trae pide permiso para conectarse", 3)
o.teclea("niega 3")
o.espera("trae habló con la red: -10")
o.teclea("registro", 2)
o.fuera()

tramas = []
datos = open("tcp49.pcap", "rb").read()
i = 24
while i < len(datos):
    cap = struct.unpack("<I", datos[i + 8:i + 12])[0]
    tramas.append(datos[i + 16:i + 16 + cap])
    i += 16 + cap
salen = [t for t in tramas if t[12:14] == b"\x08\x00" and t[23] == 6 and t[26:30] == bytes([10, 0, 2, 15])]
assert salen, "no ha salido nada por TCP"
for t in salen:
    ip = t[14:34]
    assert suma_ip(ip) == 65535, "suma de la cabecera IP mal"
    largo = struct.unpack("!H", ip[2:4])[0] - 20
    tcp = t[34:34 + largo]
    pseudo = ip[12:20] + struct.pack("!BBH", 0, 6, largo)
    assert suma_ip(pseudo + tcp) == 65535, "suma de TCP mal"
    assert ip[16:20] == bytes([10, 0, 2, 2]) and tcp[2:4] == struct.pack("!H", PUERTO), "TCP a otro sitio"
syn = [t for t in salen if t[47] & 2]
assert len(syn) == 2, "SYN: %d, y el negado no tenía que salir" % len(syn)
print("todo bien")
