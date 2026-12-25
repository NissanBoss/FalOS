import os, re, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ANCHO, ALTO, IZQUIERDA, ARRIBA = 150, 120, 53 * 12, 2 * 24
FONDO = (13, 17, 23)

sin_gorro = open(os.path.join(RAIZ, "controladores", "cernicalo.txt")).read().split()
gorro = open(os.path.join(RAIZ, "controladores", "gorro.txt")).read().split()
con_gorro = gorro + sin_gorro[len(gorro):]
dibujo = sin_gorro
fuente = open(os.path.join(RAIZ, "controladores", "pantalla.fal"), encoding="utf-8").read()
tonos = {chr(97 + int(i)): (int(r), int(v), int(a))
         for i, r, v, a in re.findall(r"pon_tono con (\d+) y (\d+) y (\d+) y (\d+)", fuente)}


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
        hasta = time.time() + 60
        while "pantalla lista" not in self.dicho():
            if time.time() > hasta:
                self.falla("no arranca")
            time.sleep(0.3)
        time.sleep(3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=2):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc"}.get(letra, letra))
        self.pide("sendkey ret", pausa)

    def lleva(self, x, y):
        for _ in range(12):
            self.pide("mouse_move -100 -100", 0.03)
        while x > 0 or y > 0:
            self.pide("mouse_move %d %d" % (min(x, 60), min(y, 60)), 0.04)
            x, y = max(x - 60, 0), max(y - 60, 0)
        time.sleep(0.4)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def foto(self):
        self.pide("screendump %s.ppm" % self.nombre, 1.5)
        with open(self.nombre + ".ppm", "rb") as f:
            _, medidas, _, puntos = f.read().split(b"\n", 3)
        ancho = int(medidas.split()[0])
        return lambda x, y: tuple(puntos[(y * ancho + x) * 3:(y * ancho + x) * 3 + 3])

    def distintos(self, subido=0, punto=None):
        punto = punto or self.foto()
        return sum(punto(IZQUIERDA + 2 * x + dx, ARRIBA + 2 * y + dy - subido * 24) != tonos.get(dibujo[y][x], FONDO)
                   for y in range(subido * 12, ALTO) for x in range(ANCHO) for dx in (0, 1) for dy in (0, 1))

    def subido(self):
        punto = self.foto()
        for renglones in range(9):
            if self.distintos(renglones, punto) == 0:
                return renglones
        return None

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
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("FalOS ha reventado")


for uno in (sin_gorro, con_gorro):
    if len(uno) != ALTO or any(len(fila) != ANCHO for fila in uno):
        sys.exit("el dibujo no mide %d por %d" % (ANCHO, ALTO))
    if not set("".join(uno)) - {"."} <= set(tonos):
        sys.exit("hay letras en el dibujo sin su color en pantalla.fal")

for fecha, dibujo in (("2026-12-23T23:00:00", sin_gorro), ("2026-12-24T00:10:00", con_gorro), ("2027-01-06T12:00:00", con_gorro), ("2027-01-07T00:10:00", sin_gorro)):
    o = Ordenador("cernicalo_dia", "-rtc", "base=" + fecha)
    o.exige(o.distintos() == 0, "el %s no sale el dibujo que toca" % fecha[:10])
    o.fuera()

dibujo = sin_gorro
o = Ordenador("cernicalo", "-rtc", "base=2026-11-05T12:00:00")
o.exige(o.distintos() == 0, "el dibujo no sale como está en cernicalo.txt")

o.lleva(IZQUIERDA + 120, ARRIBA + 100)
o.exige(0 < o.distintos() < 12 * 19 + 1, "la flecha del ratón no sale encima del dibujo")
o.lleva(20, 560)
o.exige(o.distintos() == 0, "la flecha del ratón deja marcas en el dibujo")

o.teclea("lanza serpiente", 3)
o.exige(o.subido() is None, "la ventana no tapa el dibujo")
o.teclea("para 1", 2)
subido = o.subido()
o.exige(subido is not None, "al cerrar la ventana no vuelve el dibujo")
o.exige(subido > 0, "la consola ha subido y el dibujo no")

# El renglon cruza el dibujo, y las casillas del dibujo no son letras.
renglon = "La letra y el cernícalo los pinta, píxel a píxel,"
o.lleva(6, (5 - subido) * 24 + 12)
o.pide("mouse_button 1", 0.3)
for _ in range(18):
    o.pide("mouse_move 50 0", 0.1)
o.pide("mouse_button 0", 0.4)
o.pide("sendkey ctrl-c", 1)
copiadas = re.search(r"copiaste (\d+)", o.dicho())
o.exige(copiadas and int(copiadas[1]) == len(renglon), "copiar un renglón se lleva trozos del dibujo")
o.pide("sendkey esc", 0.5)
o.lleva(20, 560)

o.teclea("rompe pantalla", 5)
o.exige(o.subido() is not None, "la pantalla nueva no lo vuelve a pintar bien")
o.fuera()

o = Ordenador("cernicalo_texto", "-vga", "cirrus")
o.pide("pmemsave 753664 4000 cernicalo_texto.mem", 1)
casillas = open("cernicalo_texto.mem", "rb").read()
o.exige(0x11 not in casillas[1::2], "sin gráficos pone casillas del dibujo")
o.fuera()
print("el cernícalo sale entero")
