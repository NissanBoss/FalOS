import base64, datetime, hashlib, ipaddress, os, random, subprocess, sys, time
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, padding, rsa
from cryptography.x509.oid import ExtendedKeyUsageOID as EKU, NameOID

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/sha512.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"
usa "comun/curva.fal"
usa "comun/poly1305.fal"
usa "comun/tls.fal"
usa "comun/dias.fal"
usa "comun/papeles.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
raices es incluye_archivo de "papeles52.lista"
tira es incluye_archivo de "papeles52.tira"
quien es region con base mas 28672 y 200

funcion di con numero
    si numero es menor que 0
        numero es 0 menos numero
    fin
    pon_en_puerto con 1016 y (cociente con numero y 100) mas 48
    pon_en_puerto con 1016 y (cociente con numero y 10) resto 10 mas 48
    pon_en_puerto con 1016 y numero resto 10 mas 48
    escribe ""
fin

funcion prueba con desde y mide y donde y nombre_mide y con_ip y hoy
    suyo es region con base mas 28672 y nombre_mide
    copia_region con suyo y 1 y tira y donde y nombre_mide
    di con (comprueba_quien_es con base y raices y tira y desde y mide y suyo y con_ip y hoy)
fin

funcion prueba_la_llave con desde y mide y firma y firma_mide y huella y hoy
    si (reparte_papeles con base y tira y desde y mide) es 0
        di con 102
        devuelve nada
    fin
    suya es region con base mas 28672 y 32
    copia_region con suya y 1 y tira y huella y 32
    si tiene_la_llave con base y tira y firma y firma_mide y suya
        di con 0
    si no
        di con 1
    fin
fin
"""
BIEN, NADIE, NOMBRE, CADUCADO, PRONTO, RELOJ, RARO = 0, 106, 107, 108, 109, 110, 102
HOY = 20810
CERO = datetime.datetime(1970, 1, 1)
azar = random.Random(52)
tira, llamadas, esperado, cuentos = bytearray(), [], [], []


def dia(n, segundos=0):
    return CERO + datetime.timedelta(n, segundos)


def guarda(letras):
    tira.extend(letras)
    return len(tira) - len(letras) + 1


def envuelve(cadena):
    dentro = b"".join(len(c).to_bytes(3, "big") + c + b"\0\0" for c in cadena)
    return b"\0" + len(dentro).to_bytes(3, "big") + dentro


def caso(cuento, cadena, sale, quien="fal.prueba.es", hoy=HOY, crudo=False):
    letras = cadena if crudo else envuelve([c if isinstance(c, bytes) else c.public_bytes(serialization.Encoding.DER) for c in cadena])
    con_ip = isinstance(quien, ipaddress.IPv4Address)
    nombre = quien.packed if con_ip else quien.encode()
    llamadas.append("prueba con %d y %d y %d y %d y %s y %d" % (guarda(letras), len(letras), guarda(nombre), len(nombre),
                                                              "verdadero" if con_ip else "falso", hoy))
    esperado.append(sale)
    cuentos.append(cuento)


def llama(nombre):
    return x509.Name([x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Fal"), x509.NameAttribute(NameOID.COMMON_NAME, nombre)])


def usos(*cuales):
    todos = dict.fromkeys(("digital_signature", "content_commitment", "key_encipherment", "data_encipherment", "key_agreement",
                           "key_cert_sign", "crl_sign", "encipher_only", "decipher_only"), False)
    todos.update(dict.fromkeys(cuales, True))
    return x509.KeyUsage(**todos)


def papel(nombre, llave, emisor, firma, sans=("fal.prueba.es",), ca=False, largo=None, desde=HOY - 30, hasta=HOY + 60,
          uso="si", para=(EKU.SERVER_AUTH,), otras=(), cual=None, limites=True, relleno=None):
    obra = (x509.CertificateBuilder().subject_name(llama(nombre)).issuer_name(llama(emisor)).public_key(llave.public_key())
            .serial_number(azar.getrandbits(120)).not_valid_before(dia(desde)).not_valid_after(dia(hasta, 86399)))
    if limites:
        obra = obra.add_extension(x509.BasicConstraints(ca, largo), True)
    if uso == "si":
        uso = usos("key_cert_sign", "crl_sign") if ca else usos("digital_signature")
    if uso:
        obra = obra.add_extension(uso, True)
    if para:
        obra = obra.add_extension(x509.ExtendedKeyUsage(para), False)
    if sans and not ca:
        obra = obra.add_extension(x509.SubjectAlternativeName(
            [s if isinstance(s, x509.GeneralName) else x509.DNSName(s) for s in sans]), False)
    for extra, obliga in otras:
        obra = obra.add_extension(extra, obliga)
    return obra.sign(firma, cual or hashes.SHA256(), rsa_padding=relleno)


R1, R2 = rsa.generate_private_key(65537, 2048), rsa.generate_private_key(65537, 4096)
E1, E2 = ec.generate_private_key(ec.SECP256R1()), ec.generate_private_key(ec.SECP384R1())
MIA, MEDIA, OTRA = (ec.generate_private_key(ec.SECP256R1()) for _ in range(3))
MIA_RSA, MEDIA_RSA = rsa.generate_private_key(65537, 2048), rsa.generate_private_key(65537, 3072)
P521 = ec.generate_private_key(ec.SECP521R1())


def raiz(nombre, llave, muere=HOY + 3000):
    publica = llave.public_key().public_numbers()
    if isinstance(llave, rsa.RSAPrivateKey):
        clase, e, letras = 1, publica.e, publica.n.to_bytes(llave.key_size // 8, "big")
    else:
        mide = llave.key_size // 8
        clase, e, letras = mide // 16, 0, publica.x.to_bytes(mide, "big") + publica.y.to_bytes(mide, "big")
    ficha = hashlib.sha256(llama(nombre).public_bytes()).digest()[:4] + bytes([clase]) + e.to_bytes(3, "big")
    return nombre + "|" + base64.b64encode(ficha + muere.to_bytes(2, "big") + len(letras).to_bytes(2, "big") + letras).decode() + "\n"


RAICES = [("Raiz RSA", R1), ("Raiz RSA larga", R2), ("Raiz P-256", E1), ("Raiz P-384", E2)]
with open("papeles52.lista", "w", encoding="ascii", newline="\n") as f:
    f.write("20773\n" + raiz("Raiz RSA", R2) + "".join(raiz(*r) for r in RAICES) + raiz("Raiz caducada", E1, HOY))

for nombre, llave in RAICES:
    for cual in (hashes.SHA256(), hashes.SHA384(), hashes.SHA512()):
        caso("%s con %s" % (nombre, cual.name), [papel("web", MIA, nombre, llave, cual=cual)], BIEN)
    medio = papel("Medio", MEDIA, nombre, llave, ca=True, largo=0)
    caso("con un intermedio de " + nombre, [papel("web", MIA, "Medio", MEDIA), medio], BIEN)
    caso("sin el intermedio de " + nombre, [papel("web", MIA, "Medio", MEDIA)], NADIE)
caso("firma PSS en el papel", [papel("web", MIA, "Raiz RSA", R1, relleno=padding.PSS(padding.MGF1(hashes.SHA256()), 32))], NADIE)
caso("con llave RSA", [papel("web", MIA_RSA, "Medio RSA", MEDIA_RSA, cual=hashes.SHA384()),
                       papel("Medio RSA", MEDIA_RSA, "Raiz RSA larga", R2, ca=True)], BIEN)
caso("con llave de una curva que no sé", [papel("web", P521, "Raiz P-256", E1)], BIEN)
caso("con llave Ed25519", [papel("web", ed25519.Ed25519PrivateKey.generate(), "Raiz P-256", E1)], RARO)

web = papel("web", MIA, "Medio", MEDIA)
medio = papel("Medio", MEDIA, "Raiz P-256", E1, ca=True)
otro = papel("Otro", OTRA, "Raiz P-256", E1, ca=True)
caso("en desorden y con uno de más", [web, otro, medio], BIEN)
caso("con un papel ilegible en medio", [web, b"\x30\x03\x02\x01\x07", medio], BIEN)
caso("el primero ilegible", [b"\x30\x03\x02\x01\x07", web, medio], RARO)
caso("firmado por sí mismo", [papel("web", MIA, "web", MIA)], NADIE)
caso("con el nombre de una raíz y otra llave", [papel("web", MIA, "Raiz P-256", OTRA)], NADIE)
caso("la raíz falsa mandada también", [papel("web", MIA, "Raiz P-256", OTRA), papel("Raiz P-256", OTRA, "Raiz P-256", OTRA, ca=True)], NADIE)
caso("raíz que caduca hoy", [papel("web", MIA, "Raiz caducada", E1)], NADIE)
caso("intermedio que caduca hoy", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, hasta=HOY)], NADIE)
caso("el que firma no es autoridad", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=False)], NADIE)
caso("sin decir si es autoridad", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, limites=False)], NADIE)
caso("autoridad que no puede firmar papeles", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, uso=usos("crl_sign", "digital_signature"))], NADIE)
caso("autoridad solo de correo", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, para=(EKU.EMAIL_PROTECTION,))], NADIE)
caso("autoridad para cualquier cosa", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, para=(EKU.ANY_EXTENDED_KEY_USAGE,))], BIEN)
caso("autoridad sin decir para qué", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, para=(), uso=None)], BIEN)
caso("intermedio caducado", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, hasta=HOY - 1)], NADIE)
caso("intermedio que aún no vale", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, desde=HOY + 1)], NADIE)
caso("intermedio con otra llave", [web, papel("Medio", OTRA, "Raiz P-256", E1, ca=True)], NADIE)
caso("dos con el mismo nombre, el segundo bueno", [web, papel("Medio", OTRA, "Raiz P-256", E1, ca=True), medio], BIEN)
caso("con nombres permitidos", [web, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, otras=[
    (x509.NameConstraints([x509.DNSName("prueba.es")], None), True)])], NADIE)
abajo = papel("Abajo", OTRA, "Medio", MEDIA, ca=True)
hoja = papel("web", MIA, "Abajo", OTRA)
caso("dos intermedios", [hoja, abajo, medio], BIEN)
caso("dos intermedios y el de arriba solo dejaba uno", [hoja, abajo, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, largo=0)], NADIE)
caso("dos intermedios y el de arriba deja uno debajo", [hoja, abajo, papel("Medio", MEDIA, "Raiz P-256", E1, ca=True, largo=1)], BIEN)
caso("un corro sin raíz", [papel("web", MIA, "A", MEDIA), papel("A", MEDIA, "B", OTRA, ca=True), papel("B", OTRA, "A", MEDIA, ca=True)], NADIE)

directo = lambda **k: papel("web", MIA, "Raiz P-256", E1, **k)
caso("caducó ayer", [directo(hasta=HOY - 1)], CADUCADO)
caso("caduca hoy", [directo(hasta=HOY)], CADUCADO)
caso("caduca mañana", [directo(hasta=HOY + 1)], BIEN)
caso("vale desde hoy", [directo(desde=HOY)], BIEN)
caso("vale desde mañana", [directo(desde=HOY + 1)], PRONTO)
caso("fecha después de 2050", [directo(hasta=40000)], BIEN)
caso("reloj de antes de la lista", [directo(desde=1)], RELOJ, hoy=20772)
caso("el día de la lista", [directo(desde=1)], BIEN, hoy=20773)
caso("reloj en 1970", [directo(desde=1)], RELOJ, hoy=0)
caso("para correo", [directo(para=(EKU.EMAIL_PROTECTION,))], NADIE)
caso("para cualquier cosa", [directo(para=(EKU.ANY_EXTENDED_KEY_USAGE,))], NADIE)
caso("sin decir para qué", [directo(para=())], BIEN)
caso("sin poder firmar", [directo(uso=usos("key_encipherment"))], NADIE)
caso("una autoridad como web", [papel("web", MIA, "Raiz P-256", E1, ca=True, otras=[
    (x509.SubjectAlternativeName([x509.DNSName("fal.prueba.es")]), False)])], NADIE)
caso("con algo obligatorio que no conozco", [directo(otras=[(x509.UnrecognizedExtension(x509.ObjectIdentifier("1.2.3.4"), b"\5\0"), True)])], RARO)
caso("con algo opcional que no conozco", [directo(otras=[(x509.UnrecognizedExtension(x509.ObjectIdentifier("1.2.3.4"), b"\5\0"), False)])], BIEN)

N = x509.DNSName
for quien, sans, sale in (
        ("FAL.Prueba.ES", ["fal.prueba.es"], BIEN), ("fal.prueba.es", ["FAL.PRUEBA.ES"], BIEN),
        ("fal.prueba.es", ["otra.es", "fal.prueba.es"], BIEN), ("fal.prueba.es", ["otra.es"], NOMBRE),
        ("fal.prueba.es", [], NOMBRE), ("web", [], NOMBRE), ("fal.prueba.es", ["*.prueba.es"], BIEN),
        ("prueba.es", ["*.prueba.es"], NOMBRE), (".prueba.es", ["*.prueba.es"], NOMBRE), ("a.b.prueba.es", ["*.prueba.es"], NOMBRE),
        ("fal.prueba.es", ["*.es"], NOMBRE), ("prueba.es", ["*.es"], NOMBRE), ("fal.prueba.es", ["*"], NOMBRE),
        ("fal.prueba.es", ["f*.prueba.es"], NOMBRE), ("fal.prueba.es", ["*al.prueba.es"], NOMBRE),
        ("fal.prueba.es", ["fal.*.es"], NOMBRE), ("fal.prueba.es", ["*.*.es"], NOMBRE),
        ("fal.prueba.es", ["fal.prueba.es.malo.es"], NOMBRE), ("fal.prueba.es", ["prueba.es"], NOMBRE),
        ("fal.prueba.es", ["fal.prueba.es\0.malo.es"], NOMBRE), ("fal.prueba.es", ["xfal.prueba.es"], NOMBRE),
        ("fal.prueba.es", [x509.RFC822Name("fal.prueba.es")], NOMBRE),
        ("fal.prueba.es", [x509.UniformResourceIdentifier("fal.prueba.es")], NOMBRE),
        ("10.0.2.2", ["10.0.2.2"], BIEN),
        (ipaddress.ip_address("10.0.2.2"), [x509.IPAddress(ipaddress.ip_address("10.0.2.2"))], BIEN),
        (ipaddress.ip_address("10.0.2.3"), [x509.IPAddress(ipaddress.ip_address("10.0.2.2"))], NOMBRE),
        (ipaddress.ip_address("10.0.2.2"), ["10.0.2.2"], NOMBRE),
        (ipaddress.ip_address("10.0.2.2"), [x509.IPAddress(ipaddress.ip_address("::ffff:10.0.2.2"))], NOMBRE),
        ("fal.prueba.es", [x509.IPAddress(ipaddress.ip_address("10.0.2.2"))], NOMBRE)):
    caso("%s con %s" % (quien, sans), [directo(sans=sans)], sale, quien=quien)

bueno = directo().public_bytes(serialization.Encoding.DER)
for cuento, letras in (("vacío", b""), ("sin papeles", b"\0\0\0\0"), ("contexto con algo", b"\1" + envuelve([bueno])[1:]),
                       ("sobra un byte", envuelve([bueno]) + b"\0"), ("falta un byte", envuelve([bueno])[:-1]),
                       ("papel que se sale", b"\0" + (len(bueno) + 5).to_bytes(3, "big") + b"\xff\xff\xff" + bueno + b"\0\0"),
                       ("papel de cero", b"\0\0\0\5\0\0\0\0\0")):
    caso(cuento, letras, RARO, crudo=True)
caso("sobra un byte dentro", [bueno + b"\0"], RARO)

for i in range(0, 8 * len(bueno)):
    if i // 8 < 16 or i % 5 == 0:
        torcido = bytearray(bueno)
        torcido[i // 8] ^= 1 << i % 8
        caso("bit %d del revés" % i, [bytes(torcido)], None)
for i in range(400):
    torcido = bytearray(bueno)
    for _ in range(azar.randrange(1, 4)):
        donde = azar.randrange(len(torcido))
        que = azar.randrange(4)
        if que == 0:
            torcido[donde] = azar.choice((0, 1, 127, 128, 129, 130, 255, 48, 3, 4, 6))
        elif que == 1:
            del torcido[donde:donde + azar.randrange(1, 9)]
        elif que == 2:
            torcido[donde:donde] = azar.randbytes(azar.randrange(1, 9))
        else:
            torcido = torcido[:max(donde, 9)]
    if bytes(torcido) != bueno:
        caso("revuelto %d" % i, [bytes(torcido)], None)

FIRMAS = {2052: 32, 2053: 48, 2054: 64}
CUAL = {32: hashes.SHA256(), 48: hashes.SHA384(), 64: hashes.SHA512()}


def caso_llave(cuento, llave, cual, firma, huella, sale):
    letras = envuelve([papel("web", llave, "Raiz P-256", E1).public_bytes(serialization.Encoding.DER)])
    cuerpo = cual.to_bytes(2, "big") + len(firma).to_bytes(2, "big") + firma if isinstance(cual, int) else firma
    llamadas.append("prueba_la_llave con %d y %d y %d y %d y %d y %d" % (guarda(letras), len(letras), guarda(cuerpo), len(cuerpo), guarda(huella), HOY))
    esperado.append(0 if sale else 1)
    cuentos.append(cuento)


huella = azar.randbytes(32)
antes = b" " * 64 + b"TLS 1.3, server CertificateVerify\0"
mal = b" " * 64 + b"TLS 1.3, client CertificateVerify\0"
for cual, mide in FIRMAS.items():
    pss = padding.PSS(padding.MGF1(CUAL[mide]), mide)
    firma = MIA_RSA.sign(antes + huella, pss, CUAL[mide])
    caso_llave("llave RSA %d" % cual, MIA_RSA, cual, firma, huella, True)
    caso_llave("llave RSA %d de otra charla" % cual, MIA_RSA, cual, firma, huella[::-1], False)
    caso_llave("llave RSA %d de quien llama" % cual, MIA_RSA, cual, MIA_RSA.sign(mal + huella, pss, CUAL[mide]), huella, False)
    caso_llave("PKCS disfrazada de %d" % cual, MIA_RSA, cual, MIA_RSA.sign(antes + huella, padding.PKCS1v15(), CUAL[mide]), huella, False)
caso_llave("PKCS de las de antes", MIA_RSA, 1025, MIA_RSA.sign(antes + huella, padding.PKCS1v15(), hashes.SHA256()), huella, False)
caso_llave("firma vacía", MIA_RSA, 2052, b"", huella, False)
caso_llave("mensaje de un byte", MIA_RSA, None, b"\4", huella, False)
caso_llave("mensaje con cola", MIA_RSA, None, b"\x08\x04\x01\x00" + firma + b"\0", huella, False)
grande = ec.generate_private_key(ec.SECP384R1())
de_256 = MIA.sign(antes + huella, ec.ECDSA(hashes.SHA256()))
de_384 = grande.sign(antes + huella, ec.ECDSA(hashes.SHA384()))
caso_llave("P-256", MIA, 1027, de_256, huella, True)
caso_llave("P-384", grande, 1283, de_384, huella, True)
caso_llave("P-256 de otro", MIA, 1027, OTRA.sign(antes + huella, ec.ECDSA(hashes.SHA256())), huella, False)
caso_llave("P-256 dicha como RSA", MIA, 2052, de_256, huella, False)
caso_llave("P-256 dicha como P-384", MIA, 1283, MIA.sign(antes + huella, ec.ECDSA(hashes.SHA384())), huella, False)
caso_llave("P-256 con ceros de más", MIA, 1027, b"\x30" + bytes([de_256[1] + 1]) + de_256[2:] + b"\0", huella, False)
caso_llave("curva que no sé", P521, 1539, P521.sign(antes + huella, ec.ECDSA(hashes.SHA512())), huella, False)

with open("papeles52.tira", "wb") as f:
    f.write(tira)
TROZOS = 3


def corre(k):
    nombre = "papeles52_%d" % k
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as f:
        f.write(CABEZA + "\n" + "\n".join(llamadas[k::TROZOS]) + '\nescribe "acabado"\n')
    subprocess.run(["fal", "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    if os.path.exists(nombre + ".txt"):
        os.remove(nombre + ".txt")
    return subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none",
                             "-serial", "file:" + nombre + ".txt", "-no-reboot"])


def lee(k):
    if not os.path.exists("papeles52_%d.txt" % k):
        return ""
    with open("papeles52_%d.txt" % k, encoding="utf-8", errors="replace") as serie:
        return serie.read()


empieza = time.time()
maquinas = [corre(k) for k in range(TROZOS)]
while time.time() < empieza + 600 and not all("acabado" in lee(k) or "X  " in lee(k) for k in range(TROZOS)):
    time.sleep(0.3)
for maquina in maquinas:
    maquina.kill()
malos = 0
for k in range(TROZOS):
    visto = [linea for linea in lee(k).splitlines() if linea]
    for cuento, sale, toca in zip(cuentos[k::TROZOS], visto, esperado[k::TROZOS]):
        if not sale.isdigit() or (int(sale) == 0 if toca is None else int(sale) != toca):
            malos += 1
            print("%s: sale %s y tenía que salir %s" % (cuento, sale, "que no" if toca is None else toca))
    if len(visto) != len(esperado[k::TROZOS]) + 1 or visto[-1] != "acabado":
        sys.exit("se paró en el %d de %d:\n%s" % (len(visto), len(esperado[k::TROZOS]), "\n".join(visto[-4:])))
if malos:
    sys.exit("%d papeles no cuadran" % malos)
print("%d papeles: %d con respuesta sabida y %d estropeados al azar, y ninguno de los estropeados cuela, en %.0f s"
      % (len(esperado), len(esperado) - esperado.count(None), esperado.count(None), time.time() - empieza))
print("todo bien")
