import os, re, subprocess, sys, time

MEGAS = 256
MARCA = "qzxmarcaxzq"

DISCOS = {
    "memoria": ["-machine", "q35", "-initrd", "disco.img", "-device", "intel-iommu,intremap=on"],
    "ide": ["-machine", "pc", "-drive", "file=disco.img,format=raw,if=ide,snapshot=on"],
}

def formas(texto):
    b = texto.encode()
    return [re.escape(b), b"".join(re.escape(bytes([c])) + b"." for c in b),
            b"".join(re.escape(bytes([c])) + b"\0{7}" for c in b)]

class Ordenador:
    def __init__(self, nombre, disco):
        self.nombre = nombre
        self.serie, self.monitor = nombre + ".txt", nombre + ".mon"
        for f in (self.serie, self.monitor):
            if os.path.exists(f):
                os.remove(f)
        self.salida = open(self.monitor, "wb")
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", str(MEGAS), "-cpu", "max", "-kernel", "sistema.bin", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", "-action", "shutdown=pause"] + DISCOS[disco],
            stdin=subprocess.PIPE, stdout=self.salida)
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
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, veces=1, segundos=40):
        hasta = time.time() + segundos
        while time.time() < hasta:
            if os.path.exists(self.serie) and self.dicho().count(frase) >= veces:
                return
            time.sleep(0.3)
        self.falla("no dice " + frase)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def volcado(self, nombre):
        if os.path.exists(nombre):
            os.remove(nombre)
        self.pide("pmemsave 0 %d %s" % (MEGAS << 20, nombre), 0.5)
        hasta = time.time() + 60
        while time.time() < hasta:
            if os.path.exists(nombre) and os.path.getsize(nombre) == MEGAS << 20:
                time.sleep(1)
                return open(nombre, "rb").read()
            time.sleep(0.3)
        self.falla("no sale el volcado")

    def estado(self):
        self.pide("info status", 1)
        with open(self.monitor, "rb") as m:
            return m.read().decode(errors="replace")

def numeros(dicho, frase):
    return [int(n) for n in re.findall(re.escape(frase) + r" (\d+)", dicho)]

def prueba(orden, disco):
    o = Ordenador("borrado_" + orden + "_" + disco, disco)
    dicho = o.dicho()
    assert "apagar: puerto 1540" in dicho and "apagar: valor 8192" in dicho, dicho
    o.teclea(MARCA)
    o.teclea("ayuda")
    o.pide("stop", 0.5)
    antes = o.volcado("antes_" + orden + ".mem")
    o.pide("cont", 0.5)
    vistas = sum(len(re.findall(f, antes, re.S)) for f in formas(MARCA))
    assert vistas > 0, "la marca no estaba en la memoria antes de " + orden
    o.teclea(orden, 0.4)
    o.pide("screendump despedida_" + orden + ".ppm", 0.5)
    o.espera("memoria: megas", 1, 60)
    hasta = time.time() + 30
    while "paused (shutdown)" not in o.estado():
        if time.time() > hasta:
            o.falla("no se ha apagado: " + o.estado()[-200:])
        time.sleep(1)
    despues = o.volcado("despues_" + orden + ".mem")
    o.pide("quit")
    o.qemu.wait(20)
    dicho = o.dicho()
    print(dicho[dicho.index("memoria: borro"):])
    for f in formas(MARCA):
        assert not re.search(f, despues, re.S), "la marca sigue en la memoria tras " + orden
    tramos = list(zip(numeros(dicho, "memoria: paginas"), numeros(dicho, "memoria: hasta")))
    if disco == "memoria":
        tramos.append((numeros(dicho, "memoria: tras el nucleo")[0], numeros(dicho, "memoria: hasta")[-2]))
    tramos.append((numeros(dicho, "memoria: nucleo")[0], numeros(dicho, "memoria: hasta")[-1]))
    for desde, hasta in tramos:
        assert desde < hasta <= MEGAS << 20, (desde, hasta)
        sucio = despues[desde:hasta].rstrip(b"\0")
        assert not sucio, "quedan %d bytes sin borrar desde %d" % (len(sucio), desde)
    megas = numeros(dicho, "memoria: megas")[0]
    assert megas >= MEGAS * 3 // 4, megas
    llenos = sum(1 for i in range(0, len(despues), 4096) if despues[i:i + 4096].strip(b"\0"))
    print("%s con el disco en %s: %d megas borrados, quedan %d paginas con algo de %d, %d antes" % (
        orden, disco, megas, llenos, len(despues) // 4096,
        sum(1 for i in range(0, len(antes), 4096) if antes[i:i + 4096].strip(b"\0"))))

for orden in sys.argv[1:] or ["apaga", "reinicia"]:
    for disco in DISCOS:
        prueba(orden, disco)
