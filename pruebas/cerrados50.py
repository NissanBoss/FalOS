import os, re, struct, subprocess, sys, time

CIERRA = "cierra_tarea con t y LA_PARARON\n    recoge_tareas con falso\n"
SITIOS = ("            estrenado es estrena_hecho con t\n",
          "    hecho es busca_mac_de con salto\n    si hecho es menor que 0\n        devuelve hecho\n    fin\n")

with open("sistema.fal", encoding="utf-8") as fuente:
    nucleo = fuente.read()
for sitio in SITIOS:
    assert nucleo.count(sitio) == 1, "ha cambiado el sitio donde cierro el programa: " + sitio
    nucleo = nucleo.replace(sitio, sitio + "    " + CIERRA)
with open("cerrados.fal", "w", encoding="utf-8", newline="\n") as fuente:
    fuente.write(nucleo)
subprocess.run(["fal", "--nucleo", "cerrados.fal"], check=True, stdout=subprocess.DEVNULL)


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "cerrados.bin",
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
            sys.exit("un programa cerrado ha tumbado a FalOS")


def tramas(nombre):
    datos = open(nombre, "rb").read()
    i = 24
    while i < len(datos):
        cap = struct.unpack("<I", datos[i + 8:i + 12])[0]
        yield datos[i + 16:i + 16 + cap]
        i += 16 + cap


o = Ordenador("cerrados50", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1",
              "-object", "filter-dump,id=f1,netdev=n1,file=cerrados50.pcap")
for quien in ("chivato", "trae", "web"):
    o.teclea("limpia")
    o.teclea("lanza " + quien, 3)
    if quien == "web":
        o.teclea("teclado 1")
        o.teclea("10.0.2.2")
    o.espera(quien + " pide permiso para conectarse")
    o.teclea("deja 1")
    o.espera(quien + " cerrado con ")
salen = [t for t in tramas("cerrados50.pcap") if t[6:9] != b"\x52\x55\x0a" and t[12:14] == b"\x08\x00"]
o.exige(not salen, "de un programa ya cerrado han salido %d paquetes" % len(salen))
print("cerrados mientras se conectan, no sale nada suyo")

o.teclea("lanza falsario", 4)
o.espera("falsario cerrado con ")
o.teclea("limpia")
o.teclea("lanza primos", 3)
o.teclea("para 1")
o.espera("primos cerrado con ")
o.fuera()
print("cerrado mientras estrena, no vuelve a correr y FalOS sigue")
print("todo bien")
