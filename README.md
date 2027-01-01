# FalOS

Un sistema operativo escrito desde cero en [Fal](https://github.com/NissanBoss/Fal),
un lenguaje de programación en español. Se construye en público, un día cada
vez: cada día, un paso que se pueda ver, subido aquí y contado en
[TikTok](https://www.tiktok.com/@fal.lang).

![FalOS recién arrancado: Fal, el cernícalo del lenguaje, delante de un ThinkPad L450, y el texto de bienvenida](capturas/dia-50-cernicalo.png)

## Por qué

Casi todo el código que corre debajo de tus programas está escrito en C, y C
deja leer y escribir la memoria fuera de donde toca. De ahí sale la mayoría de
los agujeros graves: Microsoft calcula que [cerca del 70 %](https://msrc.microsoft.com/blog/2019/07/a-proactive-approach-to-more-secure-code/)
de las vulnerabilidades que corrige son de este tipo, y Chromium da [la misma
cifra](https://www.chromium.org/Home/chromium-security/memory-safety/) para las
suyas.

Y entender cómo funciona un sistema operativo por dentro pasa casi siempre por
leer C y leer inglés. FalOS intenta las dos cosas a la vez: un sistema escrito
en un idioma que entiendes, en un lenguaje donde salirse de la memoria no es
un descuido posible, sino un error que para el sistema y dice en qué línea.

## Cómo

Hace falta el `fal` de la rama `main`, que es el que sabe compilar para
arrancar sin sistema debajo ([cómo funciona](https://github.com/NissanBoss/Fal/blob/main/NUCLEO.md)),
y [QEMU](https://www.qemu.org) para tener un ordenador virtual:

```bash
git clone https://github.com/NissanBoss/Fal
cd Fal && go build -o fal .
```

```bash
fal haz_disco.fal
```

```bash
fal --arranca sistema.fal
```

`haz_disco.fal` compila lo que hay en [programas/](programas), lo junta con los
textos de [disco/](disco) y hace un `disco.img`, y `fal --arranca` lo conecta
solo.

### En un ordenador de verdad

FalOS arranca desde un pendrive con GRUB, por BIOS y por UEFI, y no se instala:
su disco va entero en la memoria y no toca ningún disco del ordenador. Lo que
guardes se borra al apagar, salvo que le pongas contraseña: entonces se queda en
el pendrive, cifrado ([cómo](#lo-que-guardas-en-el-pendrive)). Se ha probado en un
ThinkPad L450 de 2015, por los dos caminos, y guardar en el pendrive también:
con un Verbatim por USB 3, el IOMMU encendido y la contraseña, al reiniciar
estaba todo y FalOS dijo que nadie lo había cambiado.

La imagen la hace GitHub cada vez que se sube algo (en Actions, el artefacto
`falos-pendrive`), o tú con GRUB y xorriso instalados:

```bash
fal --nucleo sistema.fal
```

```bash
fal haz_disco.fal
```

```bash
sh usb/haz_usb.sh
```

Grábala con [Rufus](https://rufus.ie) en **modo Imagen DD** (en modo ISO, Rufus
cambia el arranque de GRUB) o con `dd`. Borra el pendrive entero, también lo que
FalOS hubiera guardado en él. Luego enciende
el ordenador con el pendrive puesto y elige el pendrive en el menú de arranque
(F12 en un ThinkPad, F9 en muchos HP, F11 o F8 en muchas placas). Si no sale:

- **Quita Secure Boot.** GRUB va sin firmar, y con Secure Boot el ordenador no
  lo arranca. Se vuelve a poner después.
- **Si no arranca por UEFI, prueba por BIOS.** En la BIOS se llama CSM, Legacy o
  "Both". La misma imagen vale para los dos.
- **Si se queda parado al arrancar,** elige en el menú "FalOS sin IOMMU". Encender
  el IOMMU solo se ha probado en QEMU, y cada ordenador es un mundo.
- **Si arranca pero no puedes escribir,** mira el teclado. Los de los portátiles
  casi siempre son PS/2 por dentro y van solos. Uno USB va si el ordenador tiene
  IOMMU y está encendido en la BIOS (VT-d en Intel), o si tiene "USB Legacy
  Support", que lo hace pasar por PS/2. Si no hay nada de eso, FalOS lo dice en
  rojo al arrancar.

Dónde ha arrancado ya:

| Ordenador | Año | Por BIOS | Por UEFI | Teclado | Pantalla | Pendrive | IOMMU |
|---|---|---|---|---|---|---|---|
| ThinkPad L450 | 2015 | sí, día 17 | sí, día 19 | sí | sí | sí, día 29 | sí, día 29 |

Si lo pruebas en el tuyo, salga bien o mal, cuéntalo con la plantilla
[arranca en mi ordenador](https://github.com/NissanBoss/FalOS/issues/new?template=arranca.yml):
el modelo, cómo arrancó y una foto. Cada ordenador que aparezca aquí es uno que
alguien ha probado de verdad.

### Descargarlo, y romperlo

En [Releases](https://github.com/NissanBoss/FalOS/releases/latest) está la imagen
para el pendrive, el núcleo y el disco para QEMU, y el compilador de Fal con el
que se hizo, para Linux, Windows y Mac. La hace GitHub desde el commit de la
etiqueta, y solo la publica si pasan todas las pruebas.

Y si crees que puedes hacer que un programa se salga de lo que FalOS le deja,
[RETO.md](RETO.md) dice qué hay que conseguir, qué tiene un programa a mano y
cómo avisar. Dentro de FalOS, `reto` lo resume.

El núcleo está en [sistema.fal](sistema.fal), y los cuatro programas que necesita
para ver, oír, leer y salir a la red, en [controladores/](controladores). Lo que se va añadiendo
cada día está en el [diario](DIARIO.md).

Hoy FalOS arranca, pasa al modo de 64 bits, escribe en la pantalla con
colores y tildes, lee el teclado español con AltGr y entiende unas pocas
órdenes: `ayuda`, `limpia`, `hora`, `colores`, `encendido`, `memoria`,
`programas`, `lanza`, `tareas`, `para`, `teclado`, `tablas`, `permisos`, `permite`, `prohibe`,
`disco`, `lee`, `deja`, `niega`, `olvida`, `registro`, `cerrojo`, `bloquea`,
`sin cerrojo`, `portapapeles`, `ping`, `red`, `red directa`, `dma`, `usb`, `pendrive`, `cuelga`, `rompe`, `reto`, `reinicia` y `apaga`. Lo que escribes se corrige
con las flechas, y las de arriba y abajo traen las órdenes de antes.

Sabe cuánta memoria tiene y la reparte en páginas de 4 KB, que entrega
siempre borradas, y que borra otra vez cuando un programa las devuelve. Monta sus propias tablas de páginas: su código es de solo
lectura, los datos no se pueden ejecutar y la dirección 0 no existe, y eso
lo hace cumplir el procesador.

El reloj y el teclado avisan por interrupciones, así que mientras espera, el
procesador duerme.

Y corre programas, varios a la vez, cada uno con 10 ms de procesador por turno.
Salen del disco, y FalOS no se cree lo que dicen: mira su cabecera antes de hacer
una sola cuenta con ella, y si miente, no los carga. Van en el anillo 3, sin permisos, cada uno con sus propias tablas de páginas:
no ven la memoria de nadie. Para hacer algo, tienen que pedírselo al sistema.
Si intentan tocar un aparato o leer memoria ajena, el procesador los para y
FalOS los cierra sin que caiga nada más.

Y en sus tablas no está el núcleo. Hasta el día 19 estaba entero, marcado como
prohibido, y eso no basta: en muchos Intel de antes de 2019, como el del
ThinkPad L450, un programa puede leer por especulación lo prohibido. Es
[Meltdown](https://meltdownattack.com). Ahora cada programa solo lleva siete
páginas del núcleo, las justas para entrar y volver: el código de la puerta,
la tabla de interrupciones y su propia pila de entrada. Al entrar, FalOS
cambia a sus tablas, y al volver, a las del programa. Es lo que Linux llama
[KPTI](https://docs.kernel.org/arch/x86/pti.html). `tablas N` cuenta lo que ve
la tarea N, y la prueba automática comprueba que son menos de 16, cuando antes
eran 196.607.

Y los aparatos tampoco tocan la memoria por su cuenta. Una tarjeta de red, un
disco o un controlador USB escriben en la memoria directamente (es el DMA), sin
pasar por el procesador ni por sus tablas, así que nada de lo de arriba los
para. Si el ordenador tiene IOMMU, que Intel llama
[VT-d](https://docs.kernel.org/arch/x86/iommu.html),
FalOS lo enciende al arrancar con todas las puertas cerradas: ningún aparato de
los que vigila lee ni escribe nada que no se le haya dado, ni puede fingir una
interrupción. `dma` lo prueba con el aparato de
prueba de QEMU: lo deja copiar dentro de su página, le pide leer el código del
núcleo y escribir en una página ajena, y cuenta lo que el IOMMU ha parado y
dónde. La prueba automática lo hace con IOMMU y sin él, para que se vea que
el aparato de verdad lee cuando nadie lo para: sin IOMMU, se trae `02 B0 AD 1B`,
la firma con la que empieza FalOS.

```bash
qemu-system-x86_64 -machine q35 -device intel-iommu -device edu -kernel sistema.bin
```

El teclado USB es el primer aparato de verdad que vive ahí dentro. Su controlador
es un programa del anillo 3 que solo tiene los registros del aparato y 64 páginas,
y el aparato ve esas 64 y ninguna más. `rompe usb` le hace pedir al aparato que
lea el núcleo, y el IOMMU lo para. Sin IOMMU, FalOS no lo enciende.

El teclado que está al arrancar vale. El que se enchufa después no escribe nada
hasta que se teclea en él el código de 6 cifras que sale en la pantalla, porque
un pendrive trucado puede hacerse pasar por teclado y escribir órdenes por ti
(es el [BadUSB](https://srlabs.de/blog/usb-peripherals-turn)). `usb` dice qué hay
enchufado y a qué le hace caso.

```bash
qemu-system-x86_64 -machine q35,i8042=off -device intel-iommu,intremap=on -device qemu-xhci -device usb-kbd -kernel sistema.bin
```

```
lanza cuenta
lanza primos
lanza apaga
lanza espia
tareas
```

```
lanza gigante
lanza desborda
lanza fuera
lanza corto
lanza carta
```

Cada programa sale en su ventana, con el borde y el título del color de su
caja, como en [Qubes OS](https://www.qubes-os.org). Ese borde lo pinta el
núcleo: un programa solo le manda letras, y no puede salir de su rectángulo ni
cambiar su título. Con el ratón, las ventanas se arrastran por el título, se
traen delante con un clic y se cierran con la x, que cierra también el programa.
`disfraz` dice que es FalOS y te pide la contraseña, pero su ventana dice quién es:

```
lanza cuenta
lanza primos
lanza disfraz
```

Lo que escribes va a la consola, salvo que tú le des el teclado a un programa:
con un clic en su ventana o con `teclado N`. Mientras lo tiene, su título lo
dice, y Esc lo devuelve siempre a la consola, porque esa tecla no le llega a
ningún programa. Un programa no puede pedir el teclado ni quitárselo a otro.
En el disco hay un juego para probarlo, escrito en Fal: una serpiente que crece.
Guarda tu récord en el disco, y sigue ahí aunque apagues.

```
lanza serpiente
teclado 1
```

Un programa puede guardar hasta 464 bytes en el disco, pero solo en un archivo:
el suyo. Lo pide con una llamada, y es el núcleo quien pone el nombre, con el
del programa: `serpiente` escribe en `serpiente.dat` y en nada más. El que
escribe de verdad es el programa del disco, y no pisa lo que no entiende: si el
índice está roto, o el sitio de ese archivo cae encima de otro, no escribe ahí.
Primero escribe los datos y luego el índice, así que un apagón a medias no deja
el índice señalando a medio archivo. `veces` es el ejemplo más corto: cuenta
cuántas veces lo has lanzado.

Y ningún programa guarda nada sin preguntarte. La primera vez que lo intenta,
FalOS te dice cuántos bytes y en qué archivo, y el programa espera hasta que
contestes. `olvida` borra lo que guardó un programa de verdad: llena de ceros el
sitio donde estaba antes de quitarlo del índice.

```
lanza veces
deja 1
disco
lee veces.dat
olvida veces
```

Y lo que guarda va cifrado, sin que el programa haga nada ni lo pueda evitar.
FalOS tiene una llave de 32 bytes al azar, del generador del procesador mezclado
con el instante exacto en que pulsas cada tecla, y si no trae generador, o se
repite, solo de tus teclas. De ella saca una
clave distinta para cada programa, con BLAKE2b y su nombre: lo que guarda `veces` no lo abre la
clave de `serpiente`, aunque alguien le copie el archivo. Cada guardado se cifra
con ChaCha20 y un número que no se repite, y se firma. Si alguien cambia un bit
en el disco, el programa no recibe nada y el registro lo apunta en rojo. Si el
archivo no va cifrado, tampoco: alguien lo ha puesto ahí a mano. El cifrado lo
hace el núcleo en una página suya, así que ni el programa del disco ve nunca lo
que guarda un programa.

`invitado`, o Intro sin escribir nada en la pantalla de bloqueo, entra en modo
invitado: cierra los programas, olvida la llave, el registro, el portapapeles y a
quién dejaste guardar siempre, y desde ese momento no se escribe nada en el disco. Lo que guarden los programas
vive en la memoria del núcleo hasta que reinicies, y al reiniciar se llena de
ceros. Lo tuyo sigue en el disco, cifrado, y sin la contraseña no se abre. La
prueba automática compara el disco byte a byte antes y después de una sesión de
invitado: es idéntico.

Y al apagar o reiniciar, FalOS llena de ceros la memoria entera antes de irse,
como hace [Tails](https://tails.net/contribute/design/memory_erasure/). La
memoria no se borra sola al cortar la luz: tarda segundos, y si alguien la enfría,
minutos, lo justo para sacarla y leerla en otro ordenador. Así que `apaga` y
`reinicia` enseñan una despedida, paran todos los aparatos que escriben en la
memoria por su cuenta, ponen a cero la imagen de la pantalla, que en un portátil
vive en la memoria, y cada página que ha usado un programa o el núcleo. Lo último,
las pilas y las variables del propio núcleo, lo borra una instrucción que no
necesita ninguna de las dos, y que después apaga por ACPI o reinicia. Lo que
queda es lo que no tiene nada tuyo: el código de FalOS, las tablas con las que
arrancó y lo de la BIOS, por debajo del primer mega.

```
invitado
lanza veces
deja 1
registro
```

#### Lo que guardas en el pendrive

Si arrancas desde un pendrive, FalOS no escribe nada tuyo en él hasta que le
pones contraseña con `cerrojo`. Desde entonces, lo que guardan tus programas y
los permisos que das para siempre van al pendrive, cifrados. La próxima vez, al
escribir la contraseña, está todo.

Quien se lo lleve no sabe si hay algo guardado. Al primer arranque FalOS llena
de ruido el sitio donde guarda, y desde entonces, sin la contraseña, todo es
ruido: no hay marcas, ni número de copia, y nada dice si pusiste contraseña,
código de recuperación o contraseña de pánico, ni cuántas veces has guardado,
ni cuántos programas has hecho aquí. Y comparar las dos copias que guarda
tampoco: cada una lleva su propia sal, y no tienen ni 16 bytes iguales.
Lo que no hay se rellena con algo que no cambia al guardar, así que tampoco lo
dicen dos fotos del pendrive en días distintos. Ni FalOS lo sabe: por eso al
arrancar pide siempre la contraseña, y con Intro entras de invitado. Si en ese
pendrive no tenías nada y quieres empezar, de invitado, `pendrive borra` dos
veces. Lo que sí se ve está en [lo que no cubre](#lo-que-no-cubre).

La llave solo está en el pendrive envuelta con tu contraseña, por Argon2id con 19
MiB y dos pasadas, lo que [pide OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
Todo va cifrado con ChaCha20 y firmado con BLAKE2b, y hay siempre dos copias: la
nueva se escribe encima de la vieja, se le pide al pendrive que la asiente y se
lee para comparar. Si quitas el pendrive a medias, o alguien cambia un bit, FalOS
abre la otra y te lo dice. Si ninguna cuadra, no abre nada ni escribe encima.
Byte a byte está en [PENDRIVE.md](PENDRIVE.md).

Solo usa el pendrive del que arrancó. A cualquier otro que enchufes no le pide
más que mirar si es el suyo. Si al quitarlo FalOS no se apaga, lo siguiente que
guardes se queda en la memoria y se escribe cuando vuelva. Y si el que vuelve es
una copia vieja del tuyo, no la toca. El invitado no escribe en él.

Lo que haces con `fal` también se queda en él. Al lado de las dos copias hay
sitio para 8 programas hechos dentro, cada uno con su código. Al compilar, FalOS
te pregunta, y si le dejas, va al pendrive cifrado y firmado con tu llave. La
próxima vez que arranques desde él, al escribir la contraseña vuelven. Sin
contraseña se quedan en la memoria, y FalOS te avisa de que se borrarán al
apagar y de cómo evitarlo.

Y como un móvil, a la décima contraseña mala seguida FalOS borra la llave del
pendrive y reinicia. Lo guardado sigue ahí, cifrado, pero ya no lo abre nadie,
tampoco tú. La cuenta se apunta en el pendrive antes de mirar la contraseña:
apagar de golpe a mitad no la salta, y si no la puede apuntar, porque lo has
quitado o es de solo lectura, no la mira. Acertar la pone a cero. Así, quien
encuentre tu pendrive puesto en un ordenador con FalOS tiene diez intentos, no
diez por segundo. Y tampoco seguidos: tras cada mala, la siguiente espera el
doble, 1 s, 2, 4..., y antes de la décima son 4 minutos y 16 s. La espera sale
de la misma cuenta del pendrive, así que apagar y volver a arrancar no la
salta, y la pantalla bloqueada cuenta los segundos que faltan.

Si diez fallos lo borran todo, conviene tener copia. `pendrive copia` lee lo
guardado y tus programas tal cual están, cifrados, y te pide que cambies de
pendrive. En el otro, recién grabado con el mismo FalOS, lo escribe y lo vuelve
a leer para comparar. Uno que ya es ruido puede guardar algo con otra
contraseña, y FalOS no lo distingue, así que solo escribe en uno recién grabado
o en uno que abre tu contraseña. Cuando vuelves a
poner el tuyo, FalOS escribe en él una copia nueva, así que la de reserva se
queda un paso por detrás y nunca se confunde con él. Si pierdes el tuyo, o se
borra, arrancas desde la copia y tu contraseña la abre.

Y la contraseña se cambia sin perder nada. Tu contraseña no cifra lo tuyo:
cierra una llave de 32 bytes al azar, y es esa llave la que cifra. Así que
cambiarla no vuelve a cifrar nada, solo vuelve a cerrar la llave. `cerrojo`
te pide primero la de ahora, que cuenta como uno de los diez intentos, y luego
la nueva dos veces. FalOS escribe las dos copias del pendrive, una detrás de
otra, y desde entonces la de antes no abre ninguna. Si se apaga entre una y
otra, entra la nueva.

Y si la olvidas, `cerrojo codigo` te da un código de recuperación: 25 letras y
cifras al azar, unos 125 bits, que cierran la misma llave por otro lado. Te lo
enseña una vez, para que lo apuntes en papel, y no lo guarda en ningún sitio:
en el pendrive solo queda su huella, hecha con el mismo Argon2id. Para sacarlo
pide la de ahora, así que nadie lo saca con tu pantalla abierta. En la pantalla
bloqueada abre igual que la contraseña, cuenta en los mismos diez intentos, y al
entrar con él FalOS te pide una contraseña nueva. Si sacas otro, el de antes
deja de valer.

Y si te obligan a abrirlo, `cerrojo panico` te deja poner una segunda
contraseña. Escrita en la pantalla bloqueada, parece que entra, pero por debajo
FalOS cierra tus programas, borra de la memoria lo que hiciste y del pendrive la
llave, lo guardado y el código de recuperación, y sigue en un FalOS de cero. Lo
que hiciste con `fal` se queda donde estaba, cifrado con una llave que ya no
existe. Y tarda lo mismo que tu contraseña y que una mala: las tres calculan
las mismas huellas de Argon2id, porque si la de pánico tardara más, quien te
obliga lo notaría. Desde entonces, tu contraseña y la de pánico abren ese FalOS
vacío. Su llave se prepara al ponerla: va cerrada con la de pánico y, con otra
sal, con la tuya, y no tiene nada que ver con la de verdad, así que con la de
pánico no se saca nada de lo tuyo, ni antes ni después. Si cambias tu
contraseña, la de pánico se quita.

Y si tiras del pendrive con él abierto, o de invitado, FalOS llena de ceros la
memoria y apaga, como [Tails](https://tails.net/contribute/design/memory_erasure/):
sin despedida y sin preguntar, porque quien tira de él no siempre tiene tiempo de
escribir `apaga`. No hace falta contraseña, ni tocar el teclado, ni que la
pantalla esté desbloqueada. Lo que no habías guardado se pierde. Mientras haces
`pendrive copia`, quitarlo es lo que toca, y ahí no se apaga.

Si prefieres levantarte con él y volver, `pendrive al quitarlo bloquea`: FalOS se
bloquea en el acto y borra de la memoria la llave y lo guardado sin cifrar, pero
lo demás sigue en ella. Para volver hace falta el mismo pendrive y tu contraseña:
con otro, aunque lleve el mismo FalOS, ni siquiera la comprueba. Vale hasta que
reinicies; después, quitarlo vuelve a apagar.

Y al volver te cuenta qué pasó mientras no estabas. Cada intento se apunta en el
pendrive con su fecha y su hora antes de comprobarlo, así que si alguien se lo
llevó y probó contraseñas en otro ordenador con FalOS, al entrar tú lo ves: "Antes
de que entraras hubo 3 intentos malos con este pendrive", y a qué horas. Si
quitaste el pendrive, te dice cuándo salió y cuándo volvió. Y si a la décima se
borró todo, al arrancar te dice también a qué horas fueron.

Y cada vez que lo abres, FalOS mira que nadie haya cambiado el FalOS del
pendrive. La primera vez apunta su huella, BLAKE2b de todo el pendrive menos lo
guardado, y la firma con tu llave. Desde entonces la compara al abrirlo: si
alguien ha cambiado un solo byte de GRUB, del núcleo o de los programas, te lo
dice en rojo, y te lo seguirá diciendo. Si lo has cambiado tú a propósito,
`pendrive sella` lo da por bueno. Desde otro ordenador,
[usb/comprueba.py](usb/comprueba.py) calcula la misma huella, y cada release
trae la suya en `huella.txt`:

```
python3 usb/comprueba.py /dev/sdb huella.txt
```

En Windows, desde un PowerShell de administrador, el pendrive es
`\\.\PhysicalDriveN`, con el número que dice `Get-Disk`.

La tabla de particiones cuenta por lo que dice, no por cómo está escrita. En el
L450, entre grabar el pendrive y abrirlo, alguien la reescribió: la misma
lista de particiones, pero en otro sitio y con la copia de seguridad al final
de los 232 GB. Si contara los bytes, `huella.txt` daría una falsa alarma a
cualquiera que grabe con Rufus. Ahora cuenta las particiones; si la tabla no
cuadra con sus propios CRC32, cuenta los bytes tal cual y la huella cambia.

`pendrive` dice qué hay y la huella, y `pendrive borra` llena de ruido las dos
copias y de ceros los programas.

```
cerrojo
lanza veces
deja siempre 1
pendrive
reinicia
```

Para probarlo en QEMU con la imagen de la release:

```bash
qemu-system-x86_64 -m 512 -machine q35 -device intel-iommu,intremap=on -device qemu-xhci -drive if=none,id=lapiz,format=raw,file=falos.iso -device usb-storage,drive=lapiz
```

`notas` es un bloc de notas que guarda cifrado con tu contraseña. La clave sale
de la contraseña con [Argon2id](https://www.rfc-editor.org/rfc/rfc9106), el que
ganó el concurso de 2015 para guardar contraseñas: cada intento llena 2 MB de
memoria tres veces, así que probar contraseñas a ciegas cuesta tiempo y memoria,
también con una tarjeta gráfica. Con esa clave, la nota se cifra con ChaCha20 y
se firma con BLAKE2b: si alguien cambia un solo bit en el disco, `notas` no la
abre y te dice que la han tocado, que no es lo mismo que equivocarte de
contraseña. La sal y el número que no se repite salen del generador de azar del
procesador (RDRAND), no del reloj. Todo está escrito en Fal, en
[comun/cifrado.fal](comun/cifrado.fal), y da byte a byte lo mismo que la
biblioteca de referencia de Argon2. Al disco solo llega ruido: `lee notas.dat` lo
enseña. Y cada vez que un programa lee o escribe en el disco, el núcleo lo pinta
en la barra de arriba, con el color de su caja, donde ninguna ventana lo puede
tapar.

```
lanza notas
teclado 1
lee notas.dat
```

Y se puede programar dentro. `fal` es un editor y un compilador de Fal en el
mismo programa, escrito en Fal y sin permisos. Escribes, pulsas Fin, le pones
nombre y lo lanzas desde la consola. No hay ensamblador ni nada debajo: `fal`
pasa cada línea a los bytes que entiende el procesador y se los da a FalOS. Y
FalOS no se fía: mira la cabecera, comprueba que en el disco no hay un programa
con ese nombre ni lo ha estrenado otro, y lo carga en su propia caja, como a los
del disco.

```
lanza fal
teclado 1
```

Entiende un trozo de Fal: números enteros de 64 bits, verdadero y falso, `si`,
`mientras`, `repite`, `para cada`, funciones con recursión, `escribe`, `numero de
pregunta`, `azar entre` y `cociente`. Si una cuenta no cabe en 64 bits, si se
divide entre cero o si las llamadas se meten demasiado unas dentro de otras, el
programa se para y dice en qué línea, como Fal. Y si no usa `cociente`, que solo
existe en FalOS, el `fal` de fuera saca lo mismo.

El compilador no es la puerta. `falsario` se salta a `fal` y fabrica byte a byte
un programa que intenta guardar en el disco, y nace igual de encerrado: lo hecho
aquí no puede guardar ni leer archivos, y no puede llamarse como uno del disco ni
como uno que hizo otro.

Y lo que programas se queda. Al compilar, FalOS pregunta si `fal` puede
guardarlo: con `deja 1`, el programa y su código van al disco, cifrados con
ChaCha20 y firmados con BLAKE2b, con la misma llave que lo demás. Al reiniciar
vuelven solos, con el nombre de quien los hizo, y `fal`, con nada escrito, abre
con Fin el código de uno tuyo. Que un programa siga ahí después de reiniciar es
lo que busca un virus, así que ninguno lo consigue sin tu permiso: lo que
`falsario` fabrica también pide quedarse, y con `niega` se borra al apagar. Si
cambia un byte de lo guardado, FalOS no lo carga y lo dice. En modo invitado no
están. Y `olvida` con su nombre lo borra de la memoria y del disco, con ceros.

```
lanza fal
teclado 1
deja 1
olvida adivina
```

`registro` dice qué programa ha leído o guardado qué, y cuándo, y también lo que
decidiste tú: a quién dejaste guardar, a quién le diste el teclado y con cuántas
teclas tuyas se cerró. Ese registro solo vive en memoria: no se escribe en el
disco, se borra al apagar y ningún programa tiene forma de leerlo. La hora sale
del reloj de la placa, y está también en la barra. Y `deja siempre` recuerda un
permiso aunque reinicies: `permisos` dice quién lo tiene, y `niega` con su
nombre se lo quita.

```
lanza veces
deja siempre 1
registro
niega veces
```

`cerrojo` le pone contraseña a la pantalla. FalOS no la guarda: guarda su huella,
hecha con el mismo Argon2id, y una sal al azar. Argon2id da 64 bytes: con la
mitad se comprueba la contraseña, y con la otra se envuelve la llave que cifra lo
que guardan los programas, así que sin la contraseña no hay llave. Desde entonces arranca bloqueado,
`bloquea` lo bloquea en el acto, y se bloquea solo si pasan 5 minutos sin que
toques el teclado ni el ratón. Bloqueado, los programas siguen corriendo, pero no
les llega ni una tecla ni un clic, lo que pintan no sale en la pantalla y no se
puede escribir ninguna orden. Lo que escribes ahí solo lo ve el núcleo. Al abrir,
te dice cuántas contraseñas malas probó alguien mientras no estabas, y el
registro apunta a qué hora. Si tienes puesto Bloq Mayús, la pantalla bloqueada
te lo dice antes de que gastes un intento, y la consola también, antes de
pedirte una contraseña.

Al ponerla o cambiarla, FalOS mide la contraseña: te dice si es de las más
usadas, y si no, si es floja, regular o buena y cuánto tardaría en sacarla
alguien que copie lo cifrado y pruebe desde fuera. Cuenta con 100.000 intentos
por segundo, una docena de RTX 4090: hashcat 7 hace 1703 por segundo con
Argon2id de 64 MiB en una
([notas de hashcat 7.0.0](https://github.com/hashcat/hashcat/blob/master/docs/releases_notes_v7.0.0.md)),
y con los 19 MiB y dos pasadas de FalOS cuesta unas cinco veces menos. Mira la
lista de las más usadas, las secuencias como `abc`, `123` o `qwerty`, las
palabras con mayúscula delante y cifras detrás, y las frases con espacios, que
cuenta por palabras y no por letras. No te obliga a nada, y lo que dice no sale
por el puerto serie. Además del tiempo, dice cuánto costaría: una RTX 4090 se
alquila en [Vast.ai](https://vast.ai) desde unos 0,30 dólares la hora, así que
las doce cuestan un dólar cada 1.000 segundos.

Y si no se te ocurre ninguna, `cerrojo inventa` te da seis palabras al azar de
una lista de 1.024, todas en castellano, sin tildes ni eñes y de 4 a 7 letras,
como `nube cobre lince yate pupila sauce`. Cada una vale 10 bits, así que son
60: probando desde fuera la sacarían en 365 mil años, y costaría 11 mil
millones de dólares. Las saca del mismo azar que la llave, no las guarda en
ningún sitio ni salen por el puerto serie, y `limpia` las quita de la pantalla.
El medidor también sabe que la lista es pública: una palabra de ella cuenta
1.024 posibilidades y no 20.000, porque quien ataque también la tiene. Tres
palabras suyas, `nube cobre lince`, caen en 2 horas por 10 dólares. Para que
quepan seis, la contraseña ahora puede tener hasta 64 letras, y no 32.
Desde la 5.12, [Tails](https://tails.net/news/version_5.12/) también te sugiere
seis palabras al azar al crear su almacenamiento persistente; las suyas, en
inglés.

Como en los móviles, la pantalla bloqueada puede llevar una línea tuya, para
quien se encuentre el ordenador: `cerrojo mensaje Si lo encuentras, llama al
600 000 000`. Sale encima del candado, también al arrancar, antes de pedir la
contraseña, y `cerrojo mensaje` sin nada lo quita. Va en la cabecera de las dos
copias del pendrive, sin cifrar, porque hay que enseñarlo antes de tener la
llave, y es lo único de la cabecera que se lee sin ella: quien lo vea sabe que
el pendrive se usa. Pero entra en la firma, así que al abrirlo FalOS compara el que enseñó
con el de la copia que cuadra y, si alguien lo cambió en el pendrive, te lo dice
y vuelve a poner el tuyo. No sale por el puerto serie, solo cuántas letras
tiene, y la contraseña de pánico lo borra con lo demás.

Y si nadie vuelve, se apaga solo. Con la pantalla bloqueada la llave sigue en la
memoria, y quien se lleve el ordenador encendido tiene todo el tiempo del mundo
para intentar sacarla. Así que a los 30 minutos de bloquearse sin que nadie
entre, FalOS llena de ceros la memoria y apaga. Probar contraseñas no alarga el
plazo, entrar de invitado tampoco lo para, y el último minuto sale en la
pantalla, por si eres tú. `cerrojo apaga 10` lo cambia, de 1 a 4.320 minutos, y
`cerrojo apaga nunca` lo quita; se guarda en el pendrive, cifrado, para que quien
lo tenga no sepa cuánto le queda. Recién arrancado no cuenta: hasta que entras no
hay ninguna llave que borrar. [GrapheneOS](https://grapheneos.org/features)
reinicia el móvil por lo mismo a las 18 horas, y los iPhone, a los tres días.

Y si alguien mira por encima de tu hombro, Ctrl+Espacio tapa la pantalla al
momento, sin bloquearla: para volver no hace falta la contraseña, basta con
pulsarlo otra vez. Tapada, solo se ve la barra con la hora. Los programas siguen,
pero como con la pantalla bloqueada, no les llega ni una tecla ni un clic y lo
que pintan no sale. Ctrl+Espacio lo atiende el núcleo, como Ctrl+C, así que
ningún programa lo ve ni lo puede pulsar por ti. Y tapada se bloquea igual a los
5 minutos, y si te llevas el pendrive, se apaga igual.

```
cerrojo
cerrojo apaga 10
bloquea
registro
sin cerrojo
```

Y lo que copias solo lo ves tú. En Windows o en Linux con X11, cualquier programa
puede leer el portapapeles cuando quiera, y también cambiarlo: hay programas que
esperan a que copies la dirección de un monedero para poner la suya. En FalOS no
hay ninguna llamada para leerlo ni para escribirlo. Arrastrando el ratón sobre un
texto, en una ventana o en la consola, lo marcas; Ctrl+C lo copia y Ctrl+V lo
pega. Esas dos teclas las atiende el núcleo, como Esc, y no le llegan a ningún
programa. Lo que pegas le llega al que tiene el teclado como si lo escribieras
tú, letra a letra, y nunca pulsa Intro: pegar en la consola no ejecuta nada. La
barra dice cuántos segundos le quedan, y la barra y el registro dicen dónde lo
pegaste. A los 30 segundos, o al bloquear la pantalla, se llena de ceros.
`portapapeles` dice cuánto hay y de dónde, sin enseñarlo. `cambiazo` busca cómo
leerlo o cambiarlo, e intenta pulsar Ctrl+V por ti, y no encuentra nada.

```
lanza cambiazo
portapapeles
teclado 1
registro
olvida portapapeles
```

Y a la red solo se sale cuando tú lo pides. FalOS sabe usar dos tarjetas, y el
controlador de cada una es otro programa del anillo 3. A la NE2000 de QEMU la
mueve byte a byte por sus 32 puertos, los únicos que el procesador le deja tocar.
La Intel de los portátiles de 2013 a 2015 (I217 e I218, y la 82574 que imita QEMU)
lee y escribe la memoria por su cuenta, así que al controlador le da 4 páginas de
registros y 21 de memoria, y a la tarjeta solo esas 21, por el IOMMU: donde deja lo
que llega no puede leer, y de donde coge lo que sale no puede escribir. Sin IOMMU no
la enciende. Con `rompe red`, el controlador le pide a la tarjeta que mande el
núcleo por el cable, y no sale.

FalOS no envía nada al arrancar: ni DHCP, ni anuncios, ni una sola trama. La
dirección de fábrica de la tarjeta no la usa nunca, ni la de la Intel ni la de la
NE2000, que su controlador ya ni lee: se inventa una en cada arranque, y otra si
mueves el cable. Y si quieres ser otro sin reiniciar, `red nueva` se inventa otra
al momento y olvida la IP que te dieron, sin mandar nada: la próxima vez que
salgas, la red ve un ordenador que no ha visto nunca, y te da otra. La NE2000 de
QEMU deja pasar solo lo que va a su dirección de fábrica, aunque le pongas otra,
así que esa tarjeta lo coge todo y es el núcleo quien tira lo que no va a la
suya. Cuando haces `ping`, o dejas a un programa conectarse, le
pide una dirección a la red por DHCP diciendo lo mínimo, sin nombre ni marca
([RFC 7844](https://www.rfc-editor.org/rfc/rfc7844)), y desconfía de lo que le
contesten. [Tails](https://tails.net/contribute/design/MAC_address/) y
[Qubes](https://www.qubes-os.org/doc/anonymizing-your-mac-address/) también
cambian esa dirección, sobre Linux; aquí, además, no sale nada hasta que lo pides,
y la tarjeta está encerrada.

Después sale lo que pide `ping`: una pregunta ARP para saber quién tiene esa
dirección y cuatro ecos ICMP, uno por segundo, que llevan dentro `FalOS: solo
sale si tu lo pides.` La barra dice a quién haces ping mientras dura, el registro
lo apunta, y `red` dice cuántas tramas han salido desde que arrancó. `escucha`
busca otra forma de usar la red, no la encuentra, y cuando toca la tarjeta él
mismo, el procesador lo para. Para probarlo hay que darle la tarjeta a QEMU, que
`fal --arranca` no lo hace:

```bash
fal --nucleo sistema.fal
```

```bash
qemu-system-x86_64 -cpu max -kernel sistema.bin -drive file=disco.img,format=raw,if=ide -nic user,model=ne2k_pci
```

Y con la Intel y el IOMMU:

```bash
qemu-system-x86_64 -m 512 -machine q35 -cpu max -device intel-iommu,intremap=on -kernel sistema.bin -initrd disco.img -nic user,model=e1000e
```

```
ping
ping 10.0.2.99
lanza escucha
red
red nueva
ping
registro
```

Un programa también puede hablar con alguien de fuera, pero no sin preguntarte.
Lo pide con una llamada: una dirección, un puerto y lo que quiere mandar, un
mensaje UDP. El programa se queda esperando, y FalOS te dice quién quiere
conectarse, a qué dirección y puerto, y cuántos bytes mandaría. Con `deja N` sale
ese mensaje y la respuesta le llega solo a él; con `niega N` no sale nada, y si lo
vuelve a intentar con el mismo sitio, ni te pregunta. El permiso vale para esa
dirección y nada más: si el programa quiere hablar con otra, te vuelve a
preguntar. El del DNS es aparte: se recuerda aunque luego hable con otra. Mientras
habla, la barra dice quién y con quién, y el registro apunta
lo que dejaste, lo que negaste y cuántos bytes volvieron. `busca` le pregunta al
DNS de la red dónde está fal-lang.org y te enseña sus direcciones, sin llegar a saber
qué DNS es; `chivato` quiere
contarle a un servidor de fuera qué programas usas.

```
lanza busca
deja 1
lanza chivato
niega 2
registro
```

![busca pide permiso para preguntar al DNS, y con deja 1 le llegan las direcciones de fal-lang.org](capturas/dia-16.png)

También por TCP, con el mismo permiso, y la conexión se puede quedar abierta: el
programa manda y recibe lo que haga falta, de 4 KB en 4 KB, hasta que la cierra.
Mientras siga abierta, la barra lo dice. Y al bloquear la pantalla FalOS corta
todas las conexiones: bloqueado no sale ni entra nada por la red, y lo que un
programa pida entonces espera a que vuelvas.

`web` es un navegador. Escribes la dirección en su ventana y te enseña el texto de la
página, con los títulos en blanco y los enlaces en azul. Pregunta dos
veces: una para el DNS y otra para el servidor. En
info.cern.ch/hypertext/WWW/TheProject.html sigue la primera página web de la
historia, y se lee entera. Al servidor le dice que es el mismo navegador que dicen ser
todos los Tor Browser, porque sin decir ninguno hay webs que no abren. Ni tu idioma, ni de
qué página vienes, ni cookies. Tu IP sí la ve.

```
lanza web
teclado 1
https://fal-lang.org
deja 1
deja 1
```

Con `https://` la página va cifrada con TLS 1.3: quien esté en medio ve con qué
servidor hablas, no qué página pides ni qué te contesta, y si cambia un solo bit
`web` lo tira y te lo dice. Si una web se ha mudado a su versión cifrada, `web` te
cambia la dirección y con intro vas. Todo el TLS vive en `web`, sin permisos y en su
caja: el núcleo solo ve pasar bytes.

Con el tabulador vas de enlace en enlace, y con Mayús al revés. También vale un clic.
Abajo sale a dónde lleva de verdad, que no siempre es lo que pone, y con intro lo abres.
La flecha izquierda vuelve a la página de antes. Si la dirección no cabe, `web` te enseña
de quién es, no cómo empieza: `banco.example.com.otra-cosa.example` es de `otra-cosa.example`.

![web en FalOS con la foto de un atardecer en Yellowstone dentro de la página, y debajo los tres repetidores de Tor por los que ha venido](capturas/dia-59.png)

Las imágenes salen como `[Imagen: lo que dice que es]` y **no se bajan hasta que las
pulsas**. Cada una que se baja le cuenta a un servidor que estás ahí mirando, y muchas
veces ni siquiera es el de la página. Las que miden un punto no están para que las veas,
están para contarte, así que ni las nombra. Lee PNG, JPEG y GIF.

Para buscar, escribe palabras en vez de una dirección. `web` se las pregunta a
[DuckDuckGo](https://duckduckgo.com/lite/), y si vas por Tor, a su `.onion`, sin salir de
la red. Los enlaces que da el buscador pasan por él para apuntar cuál abres: `web` les
quita ese paso y va derecho.

![web ha buscado volcanes activos en el .onion de DuckDuckGo y enseña los primeros resultados](capturas/dia-60.png)

También rellena formularios: texto, contraseñas, casillas y listas. Al llegar a un campo
con el tabulador, abajo pone a qué web irá lo que escribas y si va sin cifrar. Hasta que
no lo mandas, no sale nada. Una contraseña no la deja escrita en una dirección, y si la
fuera a mandar sin cifrar te lo pregunta antes. Y lo que ya has mandado no lo manda otra
vez él solo, ni al volver atrás ni porque la web se lo pida: así no se compra nada dos veces.

Antes de pedir nada comprueba el certificado, y te dice quién lo firma:

```
Es quien dice ser. Lo firma ISRG Root X1
```

Se fía de 107 autoridades, sacadas de [la lista de
Firefox](https://github.com/mozilla-firefox/firefox/blob/main/security/nss/lib/ckfw/builtins/certdata.txt)
y guardadas en [comun/raices.txt](comun/raices.txt). Si el certificado es de otra web,
ha caducado, caduca hoy, o no lo firma ninguna de ellas, corta sin pedir la página, y no
hay forma de seguir adelante. Para las fechas, FalOS le dice a `web` qué día es, pero
no la hora.

`tor` hace un circuito por la red Tor. Elige al azar uno de los 183 repetidores que
trae apuntados, se conecta si le dejas, comprueba que es él y por ahí se baja el mapa
de la red. De ese mapa saca otros dos y alarga el circuito hasta tres: el primero sabe
quién eres, el tercero adónde vas, y ninguno las dos cosas. Desde ahí `web` va por ese
camino, sin preguntar al DNS: el nombre de la web lo busca el tercer repetidor.

```
lanza tor
teclado 1
deja 1
lanza web
teclado 2
https://check.torproject.org/api/ip
deja 2
```

![web pregunta a la página de Tor si llega por Tor. Contesta que sí, y la dirección que ve es la del tercer repetidor de la ventana de tor](capturas/dia-56.png)

En cuanto le das a intro en `tor`, **nada más sale directo**. No es que los programas
prometan usarlo: el núcleo tira lo que no vaya por ahí. Si el circuito se cae, `web` no
abre nada hasta que haya otro, y `ping` tampoco sale. Para volver a salir sin Tor hay que
cerrar `tor` y escribir `red directa`. La barra dice siempre cómo sales.

![La portada de web con el camino entero: este ordenador, los tres repetidores con su dirección y lo que sabe cada uno, y la página](capturas/dia-57.png)

La portada de `web` enseña el camino, y al abrir una página se queda en el borde de abajo
de la ventana. Lo pinta el núcleo encima de la ventana de `web`, que no puede leerlo ni
taparlo. Para volver a la portada, borra la dirección y pulsa intro.

También abre los `.onion`, que son webs que solo existen dentro de Tor. Se escriben como
cualquier otra dirección:

```
2gzyxa5ihm7nsggfxnu52rck2vv4rvmdlkiu3zzui5du4xyclen53wid.onion
```

![web abre la página .onion de Tor Project: contesta 200, por Tor y cifrada hasta él, y es quien dice ser porque su dirección es su llave](capturas/dia-58.png)

Esas 56 letras son su llave pública, así que no hace falta que ninguna autoridad diga que
es él. `tor` pregunta por él a uno de los seis repetidores que guardan cómo avisarle, le
propone un punto de encuentro, y cada uno llega hasta allí por sus tres repetidores. Ni él
sabe quién eres ni el punto de encuentro sabe quién es ninguno. Con `tor` cerrado, o con
la dirección mal escrita, no se pregunta nada a nadie.

Para saber quiénes son esos seis hay que tener los datos de unos siete mil. `tor` se los
baja solo cuando nadie lo usa, y cuando los tiene lo dice en su ventana. Si pides un
`.onion` antes, termina de bajarlos y la primera página tarda un par de minutos.

Cada web va por otros dos repetidores, así que el tercero de una no sabe que también
miras la otra. El primero es el mismo hasta que vuelves a pulsar intro. Si un camino no contesta, `tor` prueba solo por otro. `web` y `tor` son dos
programas y no se fían el uno del otro: con https, `tor` lleva bytes cifrados que no
puede leer, y `web` no sabe por dónde van: tú lo ves y él no. El permiso sigue yendo por web, con `deja` y
`niega`, y el registro apunta cuántos bytes han ido por Tor, no adónde.

La lista es la de [los repetidores de
arranque](https://gitlab.torproject.org/tpo/core/tor/-/blob/main/src/app/config/fallback_dirs.inc)
que Tor trae de fábrica, con la llave Ed25519 de cada uno, y está en
[comun/repetidores.txt](comun/repetidores.txt). Con cualquier otra llave, o si el
cifrado no es el que ha firmado el repetidor, cuelga.

El mapa no vale por quien lo da, sino por quien lo firma. Tor tiene nueve autoridades,
que son las de [comun/autoridades.txt](comun/autoridades.txt), y `tor` pide la firma de
cinco. Si no llega, si han cambiado una letra o si es de anteayer, cuelga y dice
por qué. Como el TLS, todo vive en su caja y sin permisos.

Los otros dos salen por sorteo, con los pesos del mapa, y nunca hay dos de la misma
familia ni de la misma red. Sus datos hay que pedírselos al primero, así que `tor` pide
los de hasta 64 repetidores a la vez y no dice cuáles va a usar. Si le esconde más de la
cuarta parte, cuelga.

Los programas nacen sin ningún permiso, tampoco el de hablar con otro. Se
hablan con mensajes, una pregunta y una respuesta, y solo si tienen una llave:
una capacidad que guarda el núcleo y que un programa no puede fabricar ni
adivinar. Las das y las quitas tú, mientras corren:

```
lanza caja
lanza curioso
lanza ladron
permite 2 1
prohibe 2 1
permisos
```

El teclado, el disco, la pantalla y la red ya no van dentro del núcleo. Son programas
del anillo 3, y el procesador solo les deja tocar lo suyo: `teclado`, el puerto
96, por el que llega también el ratón; `disco`, del 496 al 503; `red`, los 32 de la tarjeta, o los registros de la Intel; y `pantalla`, los puertos de la tarjeta gráfica y su
imagen, y lee lo que hay que pintar sin poder cambiarlo. Si uno se cuelga o se
rompe, FalOS lo nota, lo cierra y lanza otro sin que caiga nada más. Se puede
probar:

```
lanza cuenta
cuelga teclado
rompe teclado
cuelga pantalla
rompe pantalla
disco
lee carta.txt
lanza fisgon
lanza impostor
```

Cada vez que se sube algo, GitHub lo arranca en QEMU, comprueba que llega a
esperar órdenes sin reventar, lanza `apaga` y `espia` y mira que los dos acaban
cerrados y el sistema sigue. Da un permiso, lo quita y mira que `ladron` no ha
abierto nada. Cuelga y rompe el teclado, el disco y la pantalla, y comprueba que
todo vuelve. Le da una tarjeta de red y lo graba todo: con `escucha`, `fisgon` y el
controlador colgado y roto, mira que de FalOS no ha salido ni una trama; con
`ping`, que han salido una pregunta ARP y cuatro ecos con las sumas de control
bien, en orden y con su texto, y que han vuelto cuatro respuestas. Deja a `busca`
preguntar al DNS y niega dos veces a `chivato`: mira que ha salido un solo mensaje
UDP, a 10.0.2.3, con las sumas de control bien, y que hacia los servidores de
`chivato` no ha salido ni una pregunta ARP. Con TCP, `trae` manda 2.000 bytes a
un servidor de la prueba y recibe 3.000: mira que llegan enteros y en orden, que
el servidor ve el cierre con FIN, que con 6.000 se queda con los 4.096 que caben,
y que negado no sale ni el primer paquete. Con `charla` deja una conexión abierta:
trae 70.000 bytes, manda dos veces y la cierra; deja otra callada 12 segundos y
mira que la consola sigue atendiendo; y al bloquear, y al parar el programa, mira
que lo último que sale es un RST, y que bloqueado no sale nada más. Con `web` abre
una página de 80 KB, la baja entera y comprueba que en la petición no va nada más
que la dirección. Y compila un FalOS que cierra cada programa en el peor momento,
mientras lo conecta o lo estrena, y mira que no sale nada suyo y que el sistema
sigue. Con `martillo` hace todas las llamadas con números imposibles y pone a dos
programas a pedir memoria y a cambiar y leer lo mismo a la vez, alargando los
momentos en que podrían chocar. Y bloquea la pantalla justo mientras calcula tu
contraseña, y mira que la de siempre sigue abriendo. Con `web` habla TLS 1.3 con
OpenSSL, y por el camino le cambia un bit, le corta la conexión sin despedirse y le
cambia la llave a mitad: lo primero lo tira, lo segundo lo dice y lo tercero lo
sigue. A un servidor que solo sabe TLS 1.2 mira que no le pide nada. Tampoco a uno con el
certificado de otra web, caducado, que aún no vale, sin nadie conocido detrás o con
la firma cambiada por el camino, ni a ninguno si el reloj del ordenador va atrasado.
Las cuentas del cifrado, 39 casos, y las de las firmas, 245, las compara con las de
otra biblioteca, y al que lee los certificados le da más de mil, casi todos con los
bytes revueltos. Con `tor` llama a un Tor de verdad, el oficial, y mira en su registro que
el saludo le vale; y luego a uno que se pone en medio y a 16 repetidores que mienten,
cada uno en una cosa, y con todos cuelga. Las firmas Ed25519, 162, y lo que decide con
917 papeles casi todos rotos, también los compara con otra cuenta hecha aparte. Monta
una red con tres Tor de verdad que votan su propio mapa, y mira que FalOS lo da por
bueno, que si esperaba más autoridades no, y que le hacen un circuito de tres. Le da
mapas que mienten de 23 maneras, 260 más estropeados al azar, y 23 circuitos con
repetidores inventados que cortan, callan o contestan por otro. Por esos tres Tor abre
páginas con `web`, bloquea la pantalla, los mata, y mira en la red que FalOS no ha mandado
nada a nadie que no sea su primer repetidor, tampoco preguntas al DNS. En otra red igual, un
Tor publica dos `.onion`: FalOS abre uno, baja 400 KB, y con el que pide llave, el que no
existe, el mal escrito y el que se apaga dice qué pasa y no se cuelga. Lee la pantalla letra
a letra mientras va por los enlaces de una web de prueba, y punto por punto las fotos, y
mira que al servidor no le ha pedido nada que no hayas pulsado. Las imágenes las compara
con las de Pillow, y las direcciones de los enlaces con las de Python. De cientos de páginas
con formularios inventados al azar pulsa todos los botones, y lo que manda cada uno tiene que
ser letra por letra lo que mandaría un navegador. Y a las tres cosas les da cientos rotas a
propósito. Compara con Python más
de mil casos de SHA-1, AES y descompresión, y las llaves, el sorteo y la elección.
Con la Intel hace lo mismo, y además mira que la dirección de fábrica no
aparece en ninguna trama, que quitar el cable le cambia la cara, que sin IOMMU no se
enciende y que `rompe red` no saca el núcleo.
Con `red nueva`, en la Intel y en la NE2000, mira que no sale ninguna trama al
cambiar, que después todas llevan la cara nueva y ninguna la de antes, y que la
red le da otra IP.
Y le pone delante una red falsa que le miente de 39 maneras. Le da archivos que mienten sobre lo que son, y le conecta discos
hechos para romperlo. Abre cuatro ventanas, mira que cada una lleva su color y
cierra dos con el ratón. Juega a la serpiente con `disfraz` abierto al lado, y
mira que a `disfraz` no le ha llegado ni una tecla. Y escribe en el disco: arranca
dos veces, mira que la segunda se acuerda, y le conecta tres discos para que se
equivoque: uno con el índice roto, otro lleno, y otro en el que el archivo de
`veces` cae encima de su propio programa. En los dos primeros comprueba que el
disco sigue igual byte a byte, y en el tercero, que el programa sigue entero.
Le niega el permiso y mira que no se ha guardado nada, y después de `olvida`,
que donde estaba el archivo solo quedan ceros. Escribe una nota con `notas`, saca
la clave con la biblioteca de referencia de Argon2, la descifra con un ChaCha20
escrito aparte en Python, que antes pasa la prueba del RFC 8439, y comprueba la
firma, que el texto no está en el disco y que una contraseña equivocada no abre
nada. Después le cambia un bit a la nota y mira que `notas` no la abre. Pone
contraseña a la pantalla, comprueba la huella con Argon2 y mira que la contraseña
no está en el disco; arranca bloqueado y mira que una orden escrita entonces no
llega a la consola, espera 5 minutos para verlo bloquearse solo, y con un
programa esperando tu permiso, escribe `deja 1` y mira que no se lo ha dado.
Marca con el ratón una orden de la consola, la copia y la pega en la consola y
en `cambiazo`: mira que en la consola no se ha ejecutado, que a `cambiazo` le
han llegado esas 14 teclas y ni una más, que sus 49 intentos se han rechazado,
que a los 30 segundos no queda nada que pegar y que al bloquear se borra. Da un
permiso para siempre, reinicia y mira que no
vuelve a preguntar; se lo quita y mira que pregunta. Busca el registro en el
disco y no puede estar, y le mete un byte raro a la lista de permisos para ver
que FalOS la tira entera en vez de creérsela. Rompe la consola, la cuelga y la
para, y mira que cada vez FalOS lanza otra y la orden siguiente funciona; y lanza
`mandon`, que finge ser la consola, y mira que sus tres órdenes se rechazan.
Arranca desde la imagen del pendrive por BIOS: la imagen trae `guardado.img` a
ceros, al arrancar se llena de ruido, y sin contraseña ya no cambia ni un byte. Se la pone, guarda, comprueba que solo ha cambiado el sitio reservado
y que ahí no se lee ni un nombre de archivo, y lo abre desde fuera con la
biblioteca de referencia de Argon2. Después arranca la misma imagen por UEFI,
falla la contraseña, acierta, y mira que está todo. Quita el pendrive, lo vuelve a
poner, rompe el controlador, le cambia un bit a una copia y luego a las dos,
entra de invitado, y con un pendrive de solo lectura FalOS ni mira la contraseña. Teclea programas en
`fal`, los compila y los lanza: mira que salen los mismos números que con el `fal`
de fuera, que un fallo al correr dice su línea, que uno al compilar no estrena
nada y que no se puede usar el nombre de uno del disco. Y lanza `falsario`: sus
ocho trampas se rechazan, y el programa que fabrica a mano intenta guardar y
leer y se le niega las dos veces. Luego guarda un programa hecho dentro, niega
otro y lo que fabrica `falsario`, y reinicia: vuelve el primero, corre, su código
se abre en `fal`, y en el disco no se lee ni una palabra suya. Le cambia un bit
y FalOS no lo carga; entra de invitado y no está; pone contraseña y solo vuelve
al acertarla; lo olvida y en su sitio quedan ceros. Y lo mismo desde el
pendrive: sin contraseña compila y no cambia ni un byte de él; con ella guarda,
vuelve al arrancar otra vez, y la prueba lo abre desde fuera con Argon2 y lee el
código tal cual se tecleó, aunque en el pendrive no se lea ni una palabra suya.
También lo sella: al abrirlo otra vez dice que es el mismo, le cambia un bit del
núcleo y FalOS avisa en rojo sin tocar el sello, hasta que se le dice `pendrive
sella`. La huella que dice FalOS es la misma que saca `usb/comprueba.py` desde
fuera.
Y le reescribe la GPT como se la reescribieron al L450: la huella no cambia. Si
la rompe o mueve una partición, sí, dentro y fuera. Y `reinicia` reinicia.
Falla dos contraseñas y apaga de golpe: la cuenta sigue en dos. Acierta y
vuelve a cero. Y a la décima mala, la contraseña ya no abre nada desde fuera, y al
arrancar FalOS lo dice. Copia el pendrive a otro: uno con lo de otra contraseña
no lo toca, el original puesto por error tampoco, y en la copia está lo mismo
byte a byte, con un programa que la prueba abre desde fuera. Al volver el
original FalOS escribe en él y no en la copia, y arrancando desde la copia está
todo y el programa corre. Cambia la contraseña: sin la de ahora no deja, y una
mala cuenta en los diez. Después, las dos copias del pendrive abren con la nueva
y ninguna con la de antes, la llave es la misma y el programa sigue dentro. Y
con el pendrive cortado entre una copia y otra, la de antes no entra y la nueva
sí, aunque al arrancar FalOS ya no sabe cuál es la última. Saca un código de recuperación: sin la de ahora no sale, no pasa por el
puerto serie ni queda escrito en el pendrive, y fuera de FalOS abre la llave. Saca
otro y el primero ya no entra. Con el segundo, escrito en minúsculas y con
espacios, entra, pide una contraseña nueva y arrancando de cero sigue abriendo.
Con `pendrive al quitarlo bloquea`, quita el pendrive: FalOS se bloquea, y la
llave, que la prueba encuentra en la memoria antes, ya no está. Sin pendrive no comprueba la contraseña, y con otro
con el mismo FalOS tampoco, ni escribe en él. Con el tuyo entra, el programa
corre y vuelve a escribir. Y lo mismo con la pantalla ya bloqueada.
Falla dos contraseñas: en el pendrive quedan dos horas, las de ahora, y al
acertar FalOS las enseña y las borra. Quítalo y ponlo: te dice cuándo salió y
cuándo volvió. Falla tres en otro arranque y apaga de golpe: en el siguiente
salen las tres. Y en un pendrive ya borrado a la décima, al arrancar salen las
horas.
Escribe en la consola, pulsa Ctrl+Espacio y mira que la pantalla, menos la
barra, es toda de un color. Teclea, pulsa Esc, Intro y Ctrl+V y hace clic: al
destaparla, lo escrito sigue igual y no se ha ejecutado nada. Lo mismo con un
teclado USB. Y con la pantalla tapada quita el pendrive: se bloquea, ahí
Ctrl+Espacio no hace nada, y al volver entra destapada.
Con un programa hecho dentro, sus permisos y un código de recuperación, pon una
de pánico igual que la tuya: no la acepta. Pon otra, y desde fuera mira que la
llave del FalOS vacío no es la de verdad. Bloquea y entra con ella: no queda el
programa, ni los permisos, ni el código, ni el registro, ni las órdenes de
antes, y en el pendrive solo quedan ceros, cifrados con la llave del vacío.
Arranca otra vez: tu contraseña y la de pánico abren el FalOS vacío. Pon otra
de pánico y úsala nada más arrancar: borra y entra igual.
Con seis malas apuntadas, arranca y escribe otra al momento: FalOS espera sus
32 s antes de apuntarla y de mirarla. Tras la séptima, la buena espera 64 s y
entra. Y al acertar, la siguiente mala solo espera 1 s.
Pulsa Bloq Mayús: la luz del teclado se enciende y se apaga. Con él puesto,
pon una contraseña: la consola avisa antes de pedirla. Bloquea: sin Bloq Mayús
no hay aviso, con él sí, y tu contraseña escrita así no entra. Quítalo: el
aviso se va y entra. Y lo mismo con un teclado USB.
Pon de contraseña `123456`, `Contraseña2024`, `Elefante7` y `perro gato casa`:
FalOS dice de cada una lo mismo que una copia del cálculo en Python, y con Intro
sin nada al repetirla no pone ninguna. Pon `tR7.kq2-`: dice buena, y es la que
abre el pendrive desde fuera. Nada de lo que dice sale por el puerto serie.
Escribe `cerrojo inventa` dos veces: salen seis palabras de la lista, distintas
cada vez, y FalOS dice el tiempo y el coste que da el cálculo en Python. Ninguna
sale por el puerto serie, la frase entera no está en el giga de memoria fuera de
la pantalla, y tras `limpia` tampoco ahí. Ponla de contraseña: abre el pendrive
desde fuera. Pon una de 76 letras: se queda con las 64 primeras, y con esas se
entra desde la pantalla bloqueada.
Pon un mensaje: va igual en las dos copias y sale al bloquear y al arrancar,
antes de la contraseña, en su color. Cambia `600` por `699` en la copia buena
con un editor: al arrancar se ve el falso, y al entrar FalOS dice que no era el
tuyo y vuelve el de verdad. `cerrojo mensaje` sin nada lo quita de las dos, y la
de pánico también.
Escribe en la consola y mira que está en la memoria. Escribe `apaga`: el
ordenador se apaga, en toda la memoria ya no está, y lo que FalOS dice haber
borrado, 246 de los 256 MiB, son ceros. Lo mismo con `reinicia`.
Con contraseña, el pendrive abierto y algo escrito, encuentra en la memoria la
llave y lo escrito. Quita el pendrive: QEMU se apaga solo, y en los 768 MiB que
usa FalOS no queda ninguna de las dos cosas.
Pon el plazo en un minuto y bloquea. A los 25 segundos escribe una contraseña
mala: se apaga al minuto igual, y en la memoria no quedan ni la llave ni lo
escrito. Arranca otra vez y espera más de un minuto sin entrar: no se apaga.
Entra, bloquea y vuelve a tiempo: tampoco. Con `nunca`, tampoco. Y bloqueado por
quitar el pendrive, sí, y también si alguien entra de invitado. El plazo se lee
desde fuera con la llave, y en la cabecera no está.
Graba la imagen en dos pendrives y arranca uno: se llena de ruido, y solo el
principio de `guardado.img`. Al otro le pone contraseña, código de recuperación
y de pánico y guarda otra vez: los dos siguen pareciendo ruido, sin una marca
ni dieciséis ceros seguidos, con los bytes repartidos como al azar, y lo que va
sin cifrar de nuevo no ha cambiado al guardar. Desde fuera, con la contraseña,
salen las marcas y el número de copia. Arrancando, los dos piden la contraseña
igual y dicen lo mismo del código, y una mala se apunta sin que se lea `MAL1`.
En el de ruido, de invitado, `pendrive borra` una vez no escribe y dos sí, y
luego le pone contraseña. En el otro, al entrar, cuenta el intento malo y la
página 0 vuelve a ser ruido.

La idea a la que se quiere llegar es un **micronúcleo con capacidades**, como
[seL4](https://sel4.systems): un núcleo pequeño que casi no hace nada, y cada
programa y cada controlador en su propia caja, sin poder tocar lo que no se le
ha dado expresamente. Los mensajes y las capacidades ya están, y cuatro
controladores y la consola ya viven fuera del núcleo. Falta sacar lo que todavía
vive en él.

## Lo que no cubre

- **Casi todo, de momento.** De la red sabe hacer `ping`, y que un programa hable
  por UDP y TCP con quien tú digas. Un programa solo escribe su propio
  archivo, de 464 bytes como mucho.
- **Aún no es un micronúcleo.** El teclado, el disco, la pantalla, la red y la
  consola ya salieron, pero el cargador y el vigilante que los reinicia siguen
  dentro del núcleo, y un fallo ahí para todo. La consola entiende lo que
  escribes, pero lo que hace cada orden (lanzar un programa, enseñarte las
  tareas) lo sigue haciendo el núcleo. Por eso apenas adelgaza: tiene unas 16.000
  líneas, con el cifrado. La pantalla de bloqueo y el portapapeles viven en
  él.
- **La consola puede dar permisos.** Es lo que tiene que poder hacer: cuando
  escribes `deja`, es ella quien se lo pide al núcleo. La separa de los demás que
  es la única con esa llamada, que FalOS la lanza desde su propia imagen y no del
  disco, y que lo único que le llega es lo que tecleas tú.
- **De un programa que no venga con FalOS no sé nada.** El núcleo lleva la huella
  (BLAKE2b) de cada programa suyo, la calcula otra vez cada vez que lanzas uno y, si
  no cuadra, no lo lanza. Uno de fuera, como los del [reto](RETO.md), sí arranca, y
  FalOS avisa de que no lo conoce: lo que te protege de él es la caja. Los que haces
  dentro van firmados, con tu llave.
- **La huella vale lo que valga el núcleo.** Quien pueda cambiar también
  `sistema.bin` puede cambiar la lista. En el pendrive eso lo nota
  [su huella](#lo-que-guardas-en-el-pendrive), que va firmada con tu contraseña; en
  un disco suelto, nada. Y se miran los programas, no los textos de [disco/](disco).
- **La cabecera se mira, el código no.** Un programa que no miente sobre su forma
  se carga aunque sea malo. Hace lo que quiera dentro de su caja.
- **El programa de la pantalla ve todo lo que se pinta, y puede pintar mentiras.**
  No puede cambiar lo que escribe el núcleo, pero sí enseñarte otra cosa. Eso
  vale también para los bordes: el color lo decide el núcleo, pero lo pinta él.
  Los bordes te protegen de los programas, no de ese programa. Aún no hay nada
  en la pantalla de lo que te puedas fiar del todo.
- **Las ventanas son de letras.** Una ventana es un rectángulo de casillas, de 34
  por 6 si el programa no pide otro, y como mucho de 60 por 18. Un programa pone
  letras de colores en ellas, no píxeles, y caben cuatro.
- **Dentro de su ventana, un programa pinta lo que quiera.** También una ventana
  falsa, con el borde de otro color. La de verdad es la de fuera, la que lleva el
  título, y esa es la que hay que mirar.
- **Cada programa guarda 127 teclas.** Si no las lee, las siguientes se pierden,
  también las de un pegado.
- **El portapapeles es de 100 letras, sin colores ni saltos de línea.** Las
  líneas que marcas se juntan con un espacio, y por eso pegar no puede pulsar
  Intro. Si no cabe, `portapapeles` lo dice.
- **Solo se marca con el ratón.** Ni Mayús con las flechas ni doble clic.
- **30 segundos, siempre.** No se puede alargar para quien copia despacio ni
  acortar para una contraseña.
- **El núcleo sí lo ve.** Mientras dura, está sin cifrar en su memoria, como lo
  que sale en la pantalla. Al borrarse se llena de ceros.
- **Un programa puede pedirte que le pegues algo.** Lo pegado va a la ventana que
  tiene el teclado, y esa la eliges tú: si `disfraz` te pide que pegues tu
  contraseña y se la pegas, la tiene. El título de la ventana dice quién es.
- **Solo ratón PS/2.** Es el que trae QEMU, y el TrackPoint y el touchpad de
  muchos portátiles. Al hacer clic en su ventana, QEMU se queda con el ratón, y
  lo suelta con la combinación que pone en su título. Ni ratones USB ni
  pantallas táctiles.
- **Del USB, solo teclados y el pendrive de FalOS, y con IOMMU.** Ni otros
  pendrives, ni ratones, ni nada que vaya por un hub, y como mucho 4 aparatos a la
  vez, de ellos un solo pendrive. Solo controladores xHCI, los de USB 3. Las luces
  del teclado no se encienden. Y solo se ha probado en QEMU.
- **Guardar en el pendrive pide muchas cosas.** Un IOMMU encendido, un puerto USB
  sin hub, un pendrive de sectores de 512 bytes y que esté puesto al arrancar. Si
  falta algo, FalOS lo dice y lo que guardes se borra al apagar. Caben 28 archivos
  de 512 bytes: son los de los programas de FalOS, no los tuyos de otro sistema.
- **Probado en un solo pendrive y un solo portátil.** Un Verbatim en un ThinkPad
  L450, además de QEMU. La tarjeta de red del L450 se ve, pero no se ha probado
  con cable, y su teclado no es USB: un teclado USB de verdad sigue sin probarse.
- **FalOS se comprueba a sí mismo, y eso tiene un límite.** Lo comprueba el
  FalOS del pendrive, después de que escribas la contraseña. Quien lo cambie
  sabiendo lo que hace puede cambiar también la comprobación, para que diga que
  todo está igual, y apuntarse tu contraseña. Pilla un cambio torpe, uno que
  rompe algo sin querer y a quien no sepa que existe. Para fiarte de verdad,
  `usb/comprueba.py` desde un ordenador tuyo. Lo de verdad sería que el TPM del
  ordenador midiera el arranque antes de que corra nada del pendrive, y FalOS
  aún no lo hace. Y si un día tu FalOS no te pide la contraseña, alguien ha
  borrado lo que guardaste.
- **Sin la contraseña, aún se ven dos cosas.** El mensaje de la pantalla
  bloqueada, si lo pones, porque se enseña antes de la contraseña. Y los intentos
  malos y sus horas, mientras no entres, porque FalOS los apunta antes de saber
  la contraseña: van cifrados, pero con una clave que está en el mismo
  pendrive. Que es FalOS se ve siempre, porque el pendrive es el que arranca.
- **Arrancar pide siempre la contraseña.** Es el precio de que no se sepa si hay
  algo: FalOS tampoco lo sabe. Si no tienes contraseña, Intro y entras de
  invitado; para empezar a guardar, `pendrive borra` dos veces.
- **Una copia solo va a un pendrive recién grabado.** Uno que ya arrancó con
  FalOS es ruido, y puede guardar algo de otro: no lo piso. Hay que volver a
  grabarle la imagen.
- **Un cambio de contraseña cortado deja dos.** Si se corta entre las dos
  copias, cada una va con una. FalOS solo acepta la de la copia más nueva, pero
  quien quite esa copia desde fuera puede entrar con la de antes, como ya
  pasaba.
- **Una copia vieja entera no se nota.** Si alguien clona el pendrive y otro día te
  pone el clon mientras FalOS está apagado, FalOS abre lo de aquel día. Va firmado
  y es tuyo, solo que de antes. No tiene dónde apuntar cuál era la última.
- **Borrar un pendrive no borra su memoria flash.** El pendrive puede guardar
  copias de lo que se sobrescribe donde FalOS no llega. Van cifradas, pero con la
  contraseña de entonces: si la cambias porque alguien la sabe, esas copias
  siguen abriéndose con la vieja, y la llave de dentro es la misma.
- **Si olvidas la contraseña, se acabó.** No hay otra forma de abrirlo. Y quien se
  lo lleve puede probar contraseñas sin parar, en otro ordenador más rápido:
  Argon2id lo hace caro, pero una corta cae.
- **El medidor no tiene diccionario.** Solo conoce las 1.024 palabras de
  `cerrojo inventa`. Una palabra corriente sin espacios, o dos pegadas, le
  parecen mejores de lo que son: no sabe que existen. Y los tiempos y el coste
  son de hoy y de una docena de tarjetas alquiladas a precio de saldo: con más
  dinero, o dentro de unos años, salen menos.
- **La frase inventada se ve en la pantalla.** Quien mire por encima de tu
  hombro la lee entera. Y el azar es tan bueno como el de la llave: si el
  procesador no tiene RDRAND, sale del reloj y de las teclas, como ella.
- **Las diez contraseñas solo cuentan dentro de FalOS.** Quien copie el pendrive
  prueba las que quiera en su ordenador, sin FalOS y sin contador, y la cuenta va
  sin firmar en la página 0: se borra con un editor. Lo que para eso es un
  chip que guarde la llave y cuente él, como el de un iPhone o un TPM, y FalOS
  aún no usa ninguno. Además, diez malas de alguien que te gasta una broma
  borran lo tuyo: para eso está `pendrive copia`.
- **En un teclado USB, la luz de Bloq Mayús no se enciende.** El aviso sale
  igual en la pantalla, pero la luz de un USB se manda por otro camino que
  FalOS aún no usa.
- **La espera también es para ti.** Si alguien falla nueve, tu contraseña
  buena espera sus 4 minutos y 16 s como cualquier otra. Y arrancando desde el
  disco no hay pendrive donde apuntar las malas: van en la memoria, y apagar
  las pone a cero. Ahí la espera crece hasta una hora, pero solo hasta que
  apagues.
- **La copia es de ese momento.** Lo que guardes después solo va al tuyo, hasta
  que repitas `pendrive copia`. Y la copia lleva la misma llave y la misma
  contraseña, con su propia cuenta de diez: quien se lleve los dos tiene veinte
  intentos dentro de FalOS, y el doble de sitios donde encontrarla.
- **Cambiar la contraseña no cambia la llave.** Por eso no se pierde nada, y por
  eso mismo quien ya sacó la llave con la de antes la sigue teniendo. Las copias
  en otros pendrives siguen abriendo con la de antes hasta que las repitas, y si
  alguien guardó una copia del tuyo de antes del cambio, ahí la de antes sigue
  valiendo. Si crees que alguien la sabe, lo seguro es `pendrive borra` y
  empezar de cero.
- **El código de recuperación es otra llave de tu casa.** Quien lo encuentre
  entra, sin contraseña. Por eso va en papel y lejos del pendrive, y por eso es
  largo: probar códigos a ciegas, aunque se lleve el pendrive y lo intente fuera
  de FalOS, no acaba nunca. Las copias en otros pendrives guardan el código que
  hubiera al hacerlas, y los diez intentos son los mismos para los dos.
- **Con `pendrive al quitarlo bloquea`, quitar el pendrive no borra lo que tienen
  tus programas.** FalOS borra su llave y lo suyo, pero un programa que tenía
  abiertas tus notas las sigue teniendo en su memoria. Bloqueado no le llega
  ninguna tecla ni pinta nada, pero ahí están, y quien lea la memoria del
  ordenador a tiempo las ve. Por eso, si no dices nada, quitarlo apaga.
- **Quitar el pendrive apaga también si fue sin querer.** Un golpe en el cable o
  un puerto flojo, y se pierde lo que no habías guardado. Lo que ya estaba en el
  pendrive sigue ahí: cada copia se escribe entera antes de borrar la de antes.
  Y para enterarse FalOS tiene que estar vivo: si se ha colgado el núcleo o el
  controlador del USB, no pasa nada al quitarlo.
- **Tapar no es bloquear.** Quien se siente delante la destapa con Ctrl+Espacio,
  sin contraseña. Es para el que mira de lejos, no para el que se sienta: para
  ese, `bloquea`.
- **El mensaje lo lee cualquiera, y antes de entrar puede ser falso.** Va sin
  cifrar en el pendrive, así que no pongas nada que no enseñarías: quien lo
  coja lo lee sin encenderlo. Y FalOS solo lo puede comprobar con la llave:
  quien cambie los bytes consigue que la pantalla bloqueada diga otra cosa
  hasta que entres. Al entrar te enteras, pero quien lo encontró ya lo ha leído.
- **La contraseña de pánico no es invisible.** Los bytes del pendrive no dicen
  si lleva una, pero quien conozca FalOS sabe que puede. Sirve contra quien te
  obliga delante de la pantalla, no contra quien copió el pendrive antes: esa
  copia sigue abriéndose con tu contraseña, como la que hiciste con `pendrive
  copia`.
- **Otra dirección no te hace otro.** `red nueva` cambia lo que la red usa para
  reconocer al ordenador, pero no lo que dice que es FalOS: el `ping` lleva su
  nombre dentro, el DHCP pregunta siempre lo mismo y la dirección inventada se
  nota que lo es, como la de los móviles. En una red con un solo FalOS, sigue
  siendo el mismo. Y lo que se ve desde fuera, la IP pública del router, no
  cambia.
- **Las horas de los intentos son un chivato, no una prueba.** Van sin cifrar ni
  firmar en el pendrive, porque FalOS las apunta antes de saber la contraseña, y
  quien lo abra con un editor las borra, igual que la cuenta de los diez. La hora
  es la del reloj del ordenador donde los probaron, y ese reloj lo pone quien lo
  tiene delante. Y si alguien probó contraseñas fuera de FalOS, no queda nada.
- **El código del teclado nuevo para a un aparato, no a una persona.** Quien está
  delante lo lee en la pantalla igual que tú. El que ya está enchufado al arrancar
  no pasa por ahí, así que un aparato trucado que lleve puesto desde antes
  escribe. Y en un procesador sin generador de azar, recién arrancado y sin haber
  tecleado nada, el código sale de poco más que la hora.
- **En un ordenador de verdad, la pantalla es la de 1024x768 que da GRUB.**
  FalOS pinta su cuadro de 960x600 en el centro, y una pantalla más ancha lo
  estira. Si la tarjeta no tiene ese modo a 32 bits, la pantalla se queda en
  negro. Y si FalOS revienta, el aviso rojo no se ve: lo escribe en el modo de
  texto, que ahí no está.
- **La letra tiene 125 caracteres.** El español, las líneas de las cajas y poco más.
- **El programa del teclado ve todo lo que escribes**, y ahora también cómo
  mueves el ratón. Está en su caja y no puede hacer nada más, pero si alguien lo
  cambiara por otro, lo leería todo, y podría pulsar Ctrl+V por ti.
- **El disco es el IDE de siempre, o la memoria.** El IDE es el que trae QEMU, no
  el de un portátil de ahora, y el formato es uno de texto propio: ni FAT, ni
  nada que escriba otro sistema. Desde el pendrive, el disco va en la memoria, y
  sin contraseña lo que guardes se pierde al apagar.
- **El índice del disco cabe en dos sectores.** Son 1.024 bytes, y hoy quedan
  unos 210 libres. Si no cabe, el programa recibe un error y el disco no se toca.
- **Un hueco del disco no se reutiliza.** Si el sitio de antes no vale, o se ha
  borrado con `olvida`, lo siguiente se escribe al final.
- **En el disco y en `notas`, Argon2id va con 2 MB, no con 19.** [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
  pide al menos 19 MiB y dos pasadas. FalOS usa 2 MB y tres, porque es lo que un
  programa puede pedir hoy de una vez, y en QEMU sin aceleración ya tarda unos 3
  segundos. Es mucho más caro de atacar que las 20.000 vueltas de antes, pero
  menos que lo que recomiendan. En el pendrive sí son 19 MiB, porque de él depende
  todo, y en QEMU sin aceleración cada intento tarda unos 20 segundos. Y una
  contraseña corta se adivina igual.
- **El cifrado no lo ha revisado nadie.** BLAKE2b, Argon2id y ChaCha20 dan lo
  mismo que las bibliotecas de referencia en todas las pruebas, pero están
  escritos a mano en Fal. Que coincidan no demuestra que no haya un fallo en un
  caso que no se ha probado.
- **Una contraseña mala y un comprobante tocado se ven igual.** `notas` mira
  primero un comprobante hecho con la clave, y luego la firma. Si alguien cambia
  el comprobante, te dirá que la contraseña no es esa, aunque lo sea.
- **Lo que se ve en la ventana está sin cifrar.** El núcleo pone las letras de la
  nota en la ventana y el programa de la pantalla las dibuja: los dos las ven.
  Cifrar protege el disco, no la memoria.
- **Sin RDRAND, el azar sale de tus teclas.** RDRAND lo traen los procesadores
  de Intel desde 2012 y los de AMD desde 2015, pero el que QEMU pone si no le
  dices otra cosa no lo tiene: hace falta `-cpu max`. Hasta el día 18, sin él la
  llave salía de la hora, y se adivinaba en 3 segundos mirando cuándo cambió el
  archivo. Desde el día 19, el núcleo lee el reloj del ordenador, que cuenta a
  1,19 MHz, en cada tecla y en cada movimiento del ratón, y encadena esas medidas
  con BLAKE2b. Es menos que RDRAND: si un programa guarda nada más arrancar, la
  llave sale de unas decenas de medidas (cada tecla da dos: al pulsarla y al
  soltarla), y con menos de 16 FalOS no la crea. La portada lo avisa. Un disco
  del día 18 o antes que se usó sin `-cpu max` sigue con la llave de entonces:
  empieza con uno nuevo. Y quien no se fíe del generador de Intel tampoco tiene
  aquí otro.
- **El disco no va cifrado entero.** Lo que guardan los programas sí, pero los
  nombres de los archivos, lo que ocupa cada uno, los programas y `permisos.sis`
  se leen tal cual. Y si alguien borra `cerrojo.sis`, FalOS arranca sin
  contraseña: lo guardado sigue sin abrirse, porque la llave se va con él, pero
  la pantalla ya no pide nada. Si lo encuentra roto, lo dice al arrancar.
- **Sin contraseña, la llave está en el disco.** Sin `cerrojo`, la llave va en
  `llave.sis` tal cual. Así un programa no abre lo de otro, pero quien se lleve
  el disco lo abre todo. Al quitar la contraseña, FalOS lo avisa.
- **Cambiar la contraseña no cambia la llave.** Se envuelve la misma con la
  nueva. Quien guardara una copia del disco y supiera la contraseña de entonces
  saca la llave, y con ella abre también lo que se guarde después.
- **Se apaga solo si se bloqueó, y para eso hace falta contraseña.** Sin ella, o
  si empezaste de invitado, FalOS no se bloquea nunca, y encendido se queda. Y a
  quien dejes entrar de invitado con la pantalla bloqueada se le apaga al acabar
  tu plazo. Se lleva por delante lo que no habías guardado: si dejas algo
  trabajando, alarga el plazo antes. Media hora también le da a quien tenga prisa y sepa enfriar la memoria:
  para eso es quitar el pendrive.
- **Bloqueado, la llave sigue en memoria.** Los programas siguen corriendo y
  pueden pedir guardar, así que el núcleo no la olvida al bloquear. Solo al
  entrar como invitado y al reiniciar.
- **Lo guardado antes del día 14 no se abre.** Iba sin cifrar, y FalOS no puede
  distinguir un archivo viejo de uno que alguien ha puesto ahí a mano. Y una
  contraseña de antes abre la pantalla, pero no tiene llave: hasta que la vuelvas
  a poner con `cerrojo`, los programas no pueden guardar.
- **El invitado ve qué hay.** Puede lanzar los programas del disco, ver los
  nombres de los archivos con `disco` y leerlos con `lee`: ruido, pero sabe cuánto
  ocupa cada uno. Y lo de sus programas cabe en 8 huecos de 464 bytes.
- **Del modo invitado se sale reiniciando.** No hay otra forma de volver a lo tuyo,
  a propósito: así no queda nada a medias. Si en vez de `reinicia` cortas la luz,
  lo que guardaron sus programas no se llena de ceros: se queda en la memoria
  hasta que se borre sola.
- **Borrar al apagar solo sirve si apagas tú.** Si cortas la luz, se acaba la
  batería o FalOS se cuelga, no hay tiempo de nada y la memoria se queda como
  estaba. Por encima de 768 MiB FalOS no usa la memoria y tampoco la borra: lo
  que dejara ahí el sistema de antes, sigue.
- **Entre intento e intento solo espera Argon2.** No hay un tope de intentos ni
  una espera que crezca. En QEMU son unos segundos por intento; en un ordenador de
  verdad, mucho menos.
- **Los programas siguen corriendo bloqueado.** No ven teclas ni ratón y no se
  ven, pero siguen haciendo lo suyo, como pedir guardar. El permiso espera a que
  vuelvas.
- **Los ceros de `olvida` valen en este disco.** En un SSD, el propio disco puede
  guardar copias de un sector en otro sitio sin decírselo a nadie, y escribir
  ceros encima no las alcanza. Lo que guardan los programas va cifrado, así que
  esas copias son ruido; el índice, con los nombres, no.
- **El permiso para siempre va por el nombre.** Se apunta que `veces` puede
  guardar, no qué `veces`. Con los que vienen con FalOS da igual, porque otro con su
  nombre no arranca; uno tuyo, si alguien te lo cambia en el disco, sí lo hereda. Y
  quien pueda tocar el disco puede escribir `permisos.sis` a mano. Ningún programa
  de dentro puede.
- **Si el controlador de la red es otro, puede enviar lo que quiera.** El núcleo
  le da la tarjeta, no mira cada trama. Quien cambie `controladores/red.fal` o `controladores/intel.fal` y
  vuelva a compilar el núcleo, o lo cambie dentro de la imagen, puede sacar
  tramas sin que nadie haga ping. Lo que hoy lo impide es que el que hay no lo
  hace, y que la prueba automática graba todo lo que sale y mira que no hay nada.
- **La red vive en el núcleo.** ARP, IP, ICMP, UDP y TCP los arma el núcleo, no un programa.
  Es poco código, pero es más núcleo.
- **La Intel solo se ha probado en QEMU.** Es la 82574 que imita QEMU, con su red de
  usuario y con una falsa. La I217 y la I218, que son otras por dentro, están
  escritas pero sin probar en ningún ordenador. No hay wifi, ni la I219 de los
  portátiles de 2016 en adelante, ni ninguna de otra marca. Y la NE2000 sigue con
  la dirección fija de QEMU.
- **El chip de la Intel puede hablar sin FalOS.** En los portátiles de empresa lo
  comparte con el procesador de gestión de Intel (AMT), que usa la red por su cuenta
  y con la dirección de fábrica si está encendido. Se apaga en la BIOS.
- **La dirección inventada no te hace invisible.** Hasta que reinicias o mueves el
  cable es siempre la misma, hay redes que solo dejan entrar a direcciones
  apuntadas, y la forma de hablar de FalOS no se parece a la de ningún otro.
- **La red miente si quiere.** FalOS comprueba que la dirección que le dan tiene
  sentido, no que quien la da sea quien manda. Quien esté en tu red puede mandarte
  a su salida y a su DNS.
- **Poca red.** `ping` quiere números: FalOS no usa el DNS él solo. No hay
  IPv6. Un programa manda un mensaje UDP y
  espera una sola respuesta, 3 segundos como mucho. Por TCP, una conexión abierta
  por programa, cuatro en total, y nadie puede llamar a FalOS: solo llama él.
  Mientras se abre, manda o se cierra, la consola espera, 10 segundos como mucho;
  mientras recibe, no. Pedir dirección donde nadie contesta tarda hasta medio minuto.
- **`web` no tiene JavaScript ni cookies.** Una página hecha entera con JavaScript sale
  vacía. Y puedes mandar tu usuario y tu contraseña, pero no quedarte dentro: sin cookies,
  la página siguiente ya no sabe quién eres. De cada una guarda 1 MB, 8.000 líneas y 4.000
  enlaces. Con `http://` va sin cifrar: quien esté en medio, tu red o tu proveedor, ve qué
  página pides y puede cambiarla.
- **Los formularios tienen tope.** 400 campos por página, 20 casillas en las que escribir, de
  500 letras cada una, y 2.800 bytes en total por envío. No manda archivos, y un botón puesto
  fuera de su formulario no sale. Lo que solo funciona con JavaScript, tampoco.
- **El buscador es de otros.** DuckDuckGo ve lo que buscas. Por Tor no ve quién eres; sin Tor,
  tu IP sí. Y los resultados son los suyos: FalOS ni los ordena ni los comprueba.
- **Hay webs que no le abren.** Unas rechazan a ratos a quien llega por Tor, según qué
  repetidor le toque, y otras, como gnu.org, siempre: con el Tor oficial tampoco se entra.
- **Las imágenes, solo PNG, JPEG y GIF.** Ni WebP, ni AVIF, ni SVG: `web` lo dice, y si la
  dirección ya lo pone, ni las pide. De un GIF enseña el primer dibujo. Hasta 1,9 MB cada
  una, y a la vez caben dos de las grandes; al traer la tercera, las otras vuelven a ser
  texto. Hace falta pantalla gráfica.
- **Un certificado anulado cuela.** Si a una web le roban la llave, su certificado se
  puede anular antes de tiempo, y `web` no lo mira: hasta que caduque, lo da por
  bueno. Tampoco mira los registros públicos de certificados, que es como los
  navegadores pillan a una autoridad que firma lo que no debe.
- **Que sea quien dice ser no quiere decir que sea de fiar.** Una web de timos puede
  tener su certificado en regla.
- **La lista de autoridades no se pone al día sola.** Es la de Firefox del 16 de
  noviembre de 2026, y cambia con cada versión de FalOS. Faltan seis de las suyas:
  cuatro que Mozilla está retirando, una que solo vale para webs de Turquía y otra
  que usa una curva que `web` no sabe.
- **Si el reloj del ordenador va mal, los certificados también.** Si va por detrás
  de la lista, `web` lo nota y no abre nada con https. Si solo va mal por unos días,
  no puede saberlo.
- **El nombre de la web se ve aunque vaya cifrada.** El DNS va sin cifrar, y el
  saludo de TLS lleva el nombre a la vista, como en casi cualquier navegador.
- **Un solo cifrado.** TLS 1.3 con X25519 y ChaCha20-Poly1305. Con los servidores que
  solo saben TLS 1.2 o AES, `web` te dice que no se entienden.
- **El TLS lo he escrito yo.** Da lo mismo que otras bibliotecas, pero no lo ha
  revisado nadie de fuera, y las cuentas de X25519 y de AES no están hechas para tardar
  siempre lo mismo. Cada llave se usa una vez y se borra. Lo de los certificados es
  todo público, y ahí no hay llave que se pueda escapar.
- **`web` por Tor no es el Tor Browser.** Esconde tu IP, pero no te mezcla con nadie:
  dice el mismo nombre que él, pero pide las páginas a su manera, y quien lo sepa reconoce
  que es FalOS. Quien mire tu red ve que hablas con Tor. Y esto lleva cinco días hecho y no
  lo ha revisado nadie de fuera. Si te juegas algo, el [Tor Browser](https://www.torproject.org).
- **Sin https, el tercero lo lee todo.** Va cifrado hasta él, y de él a la web no. FalOS
  avisa al pedirte permiso y `web` al enseñarte la página.
- **Los `.onion` que piden llave no se abren.** `web` te lo dice. Tampoco sabe resolver el
  acertijo que ponen algunos cuando los atacan, así que en esos momentos puede no entrar.
- **Quien insista podría buscar tu primer repetidor.** Un `.onion` malo que te haga abrir
  muchos encuentros, y que tenga repetidores suyos, puede ir descartando. El Tor oficial
  lo frena con repetidores fijos también en el segundo salto, y `tor` no.
- **El primer repetidor puede sospechar que abres un `.onion`.** No ve cuál, pero hacen
  falta varios caminos seguidos, y eso no lo hace una web normal.
- **A los buzones y a los puntos de entrada no les mira la familia.** Son los que tocan, no
  los elige `tor`. Mira que el de en medio no sea de la misma red, pero podría ser del
  mismo dueño.
- **El mapa no se renueva solo.** Vale unas horas. Si dejas `tor` abierto un día entero, los
  `.onion` dejarán de encontrarse: pulsa intro en `tor` y se baja otro.
- **Que un `.onion` sea quien dice ser no quiere decir que sea de fiar.** Solo que quien
  contesta es el dueño de esa dirección. FalOS te enseña las 56 letras al pedirte
  permiso: míralas todas, que imitar las primeras es fácil.
- **Muchas webs no quieren a quien viene de Tor.** Contestan 403, o no contestan. No hay
  nada que hacer desde aquí, salvo volver a pulsar intro.
- **Al apagar, FalOS olvida que ibas por Tor.** Arranca saliendo directo, y hay que volver
  a abrir `tor`.
- **Un programa puede dibujar un camino falso en su ventana.** Lo que no puede tocar es el
  borde ni la barra de arriba. Si no cuadran, cree a esos dos.
- **Solo un programa a la vez por Tor.** El segundo espera a que acabe el primero.
- **El mapa de Tor se baja entero y no se guarda.** Cada circuito son casi 900 KB y cerca
  de un minuto. Y los datos para los `.onion`, otro mega y medio.
- **El primer repetidor sabe entre quiénes has elegido, no a quién.** Ve los datos que le
  pides, hasta 48 salidas. El Tor oficial los pide todos y no le cuenta nada. Son cinco
  megas, y aquí serían varios minutos por circuito.
- **El tercero no siempre dice desde dónde te ve llegar.** Solo contestan los que
  reparten el mapa, más o menos la mitad de las salidas. El circuito es igual de bueno.
  Y si se hablan por IPv6, lo que sale es la dirección IPv6 del segundo, no la de la lista.
- **Si no llega a dos repetidores, prueba con otros dos, y así hasta tres veces.** Uno malo
  podría cortarte los que no son suyos. A la tercera lo deja.
- **`tor` no sabe la hora, así que con las fechas del mapa deja un día de margen.** Uno
  que caducó ayer lo da por bueno, como hace el Tor oficial durante 24 horas, y uno que
  empieza mañana también, por si tu reloj no va en hora universal.
- **Los certificados de las autoridades de Tor van firmados con SHA-1.** Es lo que usa
  Tor, y `tor` no puede pedirles otra cosa. El mapa va con SHA-256.
- **Se nota que es FalOS.** El saludo de `tor` no es igual que el del Tor oficial, y
  quien lo mire de cerca puede distinguirlo.
- **Cada vez, un primer repetidor distinto.** El Tor oficial se queda meses con el mismo,
  que es más seguro: cuantos más conozcas, más fácil es dar con uno malo.
- **De cada repetidor, `tor` mira la llave nueva.** Es la Ed25519. La antigua, RSA de
  1024 bits, no la comprueba. Y como no sabe la hora, un certificado que haya caducado
  hoy mismo lo da por bueno.
- **La lista de repetidores tampoco se pone al día sola.** Es del 24 de diciembre de
  2026. De los 200 de Tor faltan 17: apagados, mudados o con un Tor anterior al 0.4.9,
  que no sabe el cifrado de `tor`.
- **Bloquear corta lo que estés bajando, y el circuito de Tor.** También si se bloquea sola por no tocar
  nada. Lo que faltaba no vuelve: hay que pedirlo otra vez.
- **El permiso va por dirección, no por lo que se manda.** FalOS te dice cuántos
  bytes salen, pero no qué llevan. Un programa al que dejas hablar con una
  dirección puede mandarle lo que quiera hasta que se cierre.
- **Una dirección es solo un número.** FalOS no sabe de quién es. 10.0.2.3 es el
  DNS de QEMU, que a su vez pregunta al de tu ordenador: dejar a `busca` es dejar
  que esa pregunta llegue a tu proveedor.
- **Un programa puede preguntar mucho.** Si le niegas una dirección, con esa ya no
  te pregunta, pero puede pedir otra, y otra. No hay tope.
- **El tiempo de `ping` va de 10 en 10 ms.** Lo mide con el reloj de los turnos,
  así que una respuesta de 1 ms dice 10 o 20.
- **El registro guarda los 16 últimos.** Si un programa repite lo mismo, se
  junta en una línea con las veces, pero uno que alterne cosas distintas puede
  empujar fuera lo de antes. Y no apunta lo que lees tú con `lee`.
- **La hora es la del reloj de la placa, en UTC.** FalOS no sabe en qué país
  estás, y si ese reloj va mal, el registro también.
- **Escribir un sector no es atómico del todo.** Si se va la luz justo mientras
  se escribe el índice, el disco puede quedar sin índice. No hay diario ni copia.
- **Un controlador que se cae siempre se relanza siempre.** No hay espera ni
  tope, y la pantalla se llena.
- **Un cuelgue tarda 1 s en notarse, o más.** Solo cuenta el tiempo en que el
  controlador pudo contestar y no lo hizo, para que un programa que acapare el
  procesador no lo haga parecer colgado. Con el procesador lleno son varios
  segundos de reloj. Las teclas que caben en la cola del aparato llegan después.
  Las que no, se pierden.
- **No hay prioridades.** Tres programas que gasten todo lo que les dan dejan a
  los controladores con un cuarto del procesador, y todo va más lento.
- **Las capacidades solo cubren hablar con otro programa.** La línea de la
  pantalla, el procesador, la memoria y los puertos se reparten sin ellas. Y las
  das tú desde la consola: un programa no le puede pasar una a otro.
- **seL4 está demostrado matemáticamente, y FalOS no.** Copiar la idea no
  copia la demostración.
- **Solo el teclado español.** Y sin €: todavía no lo he dibujado.
- **Solo el primer giga de memoria.** Si el ordenador tiene más, el resto
  no se usa todavía.
- **Parar Meltdown cuesta, y se paga siempre.** Sin PCID, cada cambio de
  tablas tira lo que el procesador tenía traducido. Con `lanza mide`, en una
  máquina virtual con aceleración, una llamada al sistema pasa de 0,2 a 0,44 µs:
  de 5,1 millones por segundo a 2,3. En QEMU sin aceleración es peor, de 1,1
  millones a 0,14, porque QEMU tira toda su caché en cada cambio. Linux lo
  abarata marcando cada juego de tablas con un número para no tirarlo, y FalOS
  aún no. Y lo paga también un procesador que no lo necesita, como un AMD o un
  Intel moderno: FalOS no pregunta.
- **Las siete páginas se pueden leer.** Son el código de la puerta, que está en
  este repositorio, las tablas que el procesador necesita para entrar y la pila
  de entrada del propio programa, con sus registros. Nada de otro programa ni
  del núcleo, pero sí dicen dónde están sus tablas, y en FalOS nada cambia de
  sitio entre un arranque y otro.
- **Meltdown no se ha lanzado contra FalOS.** Lo que se comprueba es que el
  núcleo no está en las tablas: la prueba cuenta las páginas, y `espia` ya no
  choca con un permiso sino con una página que no existe. En QEMU sin KVM el
  ataque no se reproduce, y en el portátil no lo he intentado.
- **Spectre es otra cosa.** Engaña a la predicción de saltos para que el
  propio núcleo, u otro programa, lea por adelantado lo que su código no
  leería. Pide otros arreglos, y FalOS no tiene ninguno.
- **Dos programas pueden hablarse a escondidas.** Ya no por los registros: los que
  el núcleo no guarda están apagados o vuelven a cero. Pero sí midiendo el tiempo:
  uno trabaja mucho o poco y el otro lo nota en lo que tarda lo suyo. El contador de
  ciclos del procesador lo tienen prohibido, así que va despacio, pero va, y uno sin
  red se lo puede contar a otro que sí la tenga.
- **No es seguro todavía.** Está diseñado para el aislamiento, que no es lo
  mismo. Un sistema es seguro cuando alguien de fuera intenta romperlo y no
  puede, y eso aquí aún no ha pasado: para eso está el [reto](RETO.md). No lo
  uses para nada que importe.
- **Pocos ordenadores de verdad.** Los de la tabla de arriba, y nada más. En
  otro puede fallar el teclado, el reloj o la pantalla, y la red solo está
  escrita para las Intel I217 e I218, sin probar.
- **El IOMMU solo se ha probado en QEMU.** Por BIOS y por UEFI, pero nunca en un
  ordenador de verdad.
- **Lo que pide la BIOS se da sin mirar.** Algunos aparatos, como el USB que
  imita un teclado PS/2, usan trozos de memoria que la BIOS se reserva (RMRR).
  FalOS se los da tal cual, salvo al USB, al que se los quita cuando lo coge, y
  si pide algo que no sabe dar, no enciende el IOMMU. Ese camino no se ha probado: QEMU no pide ninguno.
- **Una sola unidad de IOMMU.** Un ordenador puede tener varias. FalOS
  enciende la primera que no sea la de la gráfica integrada. Esa la deja
  apagada, porque la pantalla se lee de la memoria por su cuenta, y cerrarle
  la puerta la dejaría en negro. Si hay más, `dma` lo dice, y lo que vigilan
  sigue sin vigilar.
- **Las interrupciones, solo si el IOMMU sabe.** Si no trae remapeo de
  interrupciones, o al encenderlo FalOS deja de oír su propio reloj, lo apaga, y
  entonces un aparato puede fingir una. `dma` lo dice.
- **Desde un pendrive, lo que haces con `fal` solo se queda con contraseña.**
  Sin ella, FalOS no escribe en el pendrive y lo que compilas se borra al apagar.
- **Dos fotos del pendrive dicen qué hueco cambió.** Un programa hecho con `fal`
  se guarda entero en su hueco, las 29 páginas aunque ocupe una, así que quien
  compare dos fotos no sabe cuánto mide, pero sí que en ese hueco se guardó o se
  borró algo.
- **Con la contraseña de pánico, tus programas se quedan en el pendrive.**
  Cifrados, con una llave que ya no existe: borrarlos tardaría, y el tiempo
  delataría la de pánico. Quien tenga una copia de antes del pendrive y tu
  contraseña los abre, como abriría todo lo demás.
- **Abrir con tu contraseña cuesta lo que una mala.** FalOS calcula todas las
  huellas de Argon2id aunque la primera ya acierte, para que el tiempo no
  distinga la tuya de la de pánico. Y al arrancar son el doble que con la
  pantalla bloqueada, cuatro, porque cada copia lleva su sal y FalOS no sabe
  cuál es la buena hasta tener la llave. Poner la contraseña, el código o la de
  pánico también cuesta el doble.
- **Hasta 8 programas hechos dentro**, de 64 KB cada uno y 32.000 letras de
  código. Y lo que escribes en `fal` solo se guarda al compilarlo bien: si lo
  cierras antes, se pierde.
- **Una copia vieja entera del disco no se nota.** Cada trozo va firmado y atado
  a su guardado, así que un byte cambiado o trozos de dos guardados mezclados no
  pasan. Pero si alguien copia el disco hoy y lo pone mañana, vuelve el programa
  de hoy, entero y bien firmado.
- **Si se apaga a mitad de guardar, ese programa se pierde.** La cabecera se
  escribe la última: lo viejo deja de cuadrar, FalOS lo dice y no lo carga, pero
  no lo recupera.
- **Un trozo de Fal, no Fal entero.** Sin decimales, sin textos en variables, sin
  listas ni objetos. `entre` tiene que dar exacto, o el programa se para y te
  dice que uses `cociente` o `resto`.
- **Un editor sencillo.** Sin copiar y pegar, sin deshacer y sin buscar. Y con
  cada tecla repinta la ventana entera.
- **El compilador no optimiza.** Cada cuenta pasa por la pila, así que lo
  compilado dentro va más lento que lo compilado fuera.
- **Solo x86-64**, arrancado por multiboot: con QEMU o con GRUB. Ni ARM ni
  Secure Boot.

## Filosofía

- **Un día, un paso que se vea.** Mejor poco y funcionando que mucho a medias.
- **No se promete lo que no se ha comprobado.** Lo que dice este README lo
  comprueba la prueba automática, o no lo dice.
- **Nadie tiene más permisos de los que necesita.** Tampoco el propio núcleo.
- **Los errores enseñan.** Cuando algo falla, la pantalla dice qué, en qué
  línea y cómo arreglarlo, como en el resto de Fal.
- **En castellano.** El código, los mensajes y el diario.

## Otros que hacen algo parecido

- [SerenityOS](https://github.com/SerenityOS/serenity) también nació en
  público, con vídeos de su autor programándolo. Es C++ y quiere ser un
  escritorio completo; FalOS va a paso de día y pone el aislamiento por
  delante.
- [TempleOS](https://templeos.org) se escribió en un lenguaje propio, HolyC,
  y también se programa desde dentro, pero sin ninguna protección: todo corre
  con todos los permisos, también lo que acabas de escribir. En FalOS, lo que
  compilas nace en una caja.
- [Project Oberon](https://www.projectoberon.net) es un sistema entero que se
  escribe y se compila a sí mismo, desde dentro. Todos sus módulos comparten la
  misma memoria; en FalOS, el compilador y lo que compila van cada uno en la
  suya.
- [BlockBlock](https://objective-see.org/products/blockblock.html) vigila en macOS
  los sitios desde donde un programa puede arrancar solo al encender, y avisa
  cuando alguien se instala ahí. En FalOS no hay un sitio así que vigilar: lo
  único que vuelve al reiniciar es lo que dejaste guardar, cifrado con tu llave.
- [Redox](https://www.redox-os.org) es un micronúcleo en Rust, con la misma
  idea de seguridad de memoria. Está mucho más avanzado; FalOS se construye
  desde cero y a la vista, para que se entienda cada paso.
- [Qubes OS](https://www.qubes-os.org) aísla con máquinas virtuales sobre Xen
  y Linux, y de él salen los bordes de colores y la idea del portapapeles: entre
  dos cajas, lo copiado solo pasa con Ctrl+Mayús+C y Ctrl+Mayús+V. FalOS busca
  ese aislamiento en el diseño del propio núcleo, sin máquinas virtuales.
  También encierra el USB, en una máquina virtual aparte, y
  [puede preguntarte](https://doc.qubes-os.org/en/latest/user/how-to-guides/how-to-use-usb-devices.html)
  antes de hacer caso a un teclado nuevo.
- [USBGuard](https://usbguard.github.io) deja elegir qué aparatos USB acepta
  Linux, con una lista hecha de lo que cada uno dice ser, y un aparato puede
  mentir en eso. El código de FalOS no pregunta al aparato quién es: comprueba
  que quien teclea está viendo la pantalla.
- [Tails](https://tails.net) arranca sin tocar el disco del ordenador y lo olvida
  todo al apagar. El modo invitado de FalOS es esa idea dentro del sistema de
  siempre: entras sin contraseña, usas lo que hay, y no se escribe nada. Y su
  [almacenamiento persistente](https://tails.net/doc/persistent_storage/index.en.html)
  guarda en el pendrive, cifrado, lo que tú elijas. Es una partición entera con
  LUKS, caben todos tus archivos y lleva años en uso: para guardar algo
  importante, usa ese. En FalOS cabe muy poco, pero todo va cifrado y firmado, y
  el controlador del pendrive corre sin permisos y con el IOMMU vigilándolo.
- [Heads](https://github.com/linuxboot/heads) y el
  [Anti Evil Maid](https://github.com/QubesOS/qubes-antievilmaid) de Qubes
  comprueban que nadie haya tocado el arranque con el TPM del ordenador, antes
  de que corra nada que se pueda cambiar. Eso es lo de verdad, y FalOS no lo
  hace: se comprueba él mismo, que solo sirve contra quien no sabe que lo hace.
  A cambio no pide un firmware especial ni un TPM, y la huella se comprueba
  desde cualquier ordenador con un Python corto.
- [OpenSnitch](https://github.com/evilsocket/opensnitch) y
  [Little Snitch](https://www.obdev.at/products/littlesnitch) avisan cuando un
  programa quiere conectarse, pero viven encima de un sistema que se lo deja
  hacer a cualquiera. En FalOS el aviso no es un añadido: la única forma de
  salir es pedírtelo, y el permiso vale para una sola dirección.

## Licencia

MIT.
