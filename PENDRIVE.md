# Cómo se guarda en el pendrive

Para quien quiera leerlo con su propio programa, o romperlo. La prueba automática
lo abre desde fuera con un Python que no usa nada de FalOS:
[pruebas/pendrive.py](pruebas/pendrive.py), que es el paso "Guardar en el pendrive" de
[arranca.yml](.github/workflows/arranca.yml).

## Dónde

En la imagen hay un archivo, `/boot/guardado.img`, de 987.136 bytes. FalOS lo busca
por su nombre en el sistema de archivos ISO 9660 del pendrive. No escribe fuera
de él. En la imagen viene a ceros, y no lleva marca.

| Desde | Mide | Qué es |
|---|---|---|
| 0 | 4.096 | Ruido, y dentro de él los intentos malos y sus horas, cifrados. |
| 4.096 | 16.384 | Una copia. |
| 20.480 | 16.384 | La otra. |
| 36.864 | 950.272 | Lo que haces con fal: 8 huecos de 29 páginas de 4.096. |

Y solo usa el pendrive del que arrancó: compara los 4.096 primeros bytes de
`/boot/disco.img` con los que GRUB dejó en la memoria.

## Sin la contraseña, ruido

Al primer arranque, si la página 0 y las dos copias son ceros, FalOS llena todo
`guardado.img` de ChaCha20 con una clave y un número sacados del azar, que no
guarda. Desde ese momento las 241 páginas son ruido, tengan algo o no, y ni FalOS sabe ya
distinguir un pendrive con algo guardado de uno que solo tiene ruido. Por eso al
arrancar pide siempre la contraseña: con Intro y nada escrito entras de
invitado. Para empezar de cero en uno que solo tiene ruido, de invitado,
`pendrive borra` dos veces.

Sin la contraseña no se lee ninguna marca, ni el número de copia, ni si hay
sello, código de recuperación o contraseña de pánico, ni si la de pánico ya se
usó. Lo que no hay se rellena con ChaCha20 de la llave y un número fijo, distinto
en cada copia, así que al volver a guardar no cambia: dos fotos del pendrive en
días distintos tampoco dicen qué hay. Dos cosas sí se ven: el mensaje de la
pantalla bloqueada, si lo pones, y los intentos malos mientras no entres.

Y las dos copias no tienen ni 16 bytes iguales. Hasta el día 48 llevaban la misma
sal, la misma huella y el mismo relleno, y comparándolas se veía que había una
contraseña, aunque cada copia por separado pareciera ruido. Ahora cada una tiene
su sal, y la prueba falla si encuentra 16 bytes repetidos en `guardado.img`.

## Una copia

| Desde | Mide | Qué es |
|---|---|---|
| 0 | 8 | `FALPEN01`, cifrado. |
| 8 | 4 | El número de copia, del byte bajo al alto, cifrado. Vale la mayor que cuadre. |
| 12 | 4 | `CER3`, cifrado. |
| 16 | 16 | La sal de Argon2id, al azar y distinta en cada copia. |
| 32 | 32 | La primera mitad de la huella, para saber si la contraseña es esa. |
| 64 | 32 | La llave, en XOR con la segunda mitad de la huella. |
| 96 | 12 | El número que no se repite de ChaCha20, al azar en cada copia. |
| 108 | 32 | La firma. |
| 140 | 4 | `SEL1`, si ya tiene sello. Si no, ceros. Cifrado. |
| 144 | 32 | El sello: la huella del FalOS de este pendrive. Cifrado. |
| 176 | 4 | `REC1`, si tiene código de recuperación. Si no, ceros. Cifrado. |
| 180 | 16 | La sal del código. |
| 196 | 32 | La primera mitad de la huella del código. |
| 228 | 32 | La llave, en XOR con la segunda mitad de la huella del código. |
| 260 | 4 | `PAN1`, si tiene contraseña de pánico, o `PAN2` si ya se usó. Si no, ceros. Cifrado. |
| 264 | 16 | La sal de la de pánico. |
| 280 | 32 | La primera mitad de la huella de la de pánico. |
| 312 | 32 | La llave del FalOS vacío, en XOR con la segunda mitad de esa huella. |
| 344 | 16 | Otra sal, para tu contraseña. |
| 360 | 32 | La primera mitad de la huella de tu contraseña con esa sal. |
| 392 | 32 | La llave del FalOS vacío, en XOR con la segunda mitad de esa huella. |
| 424 | 4 | Si tiene mensaje para la pantalla bloqueada, BLAKE2b de 4 bytes, con 32 ceros de clave, de los 81 siguientes. |
| 428 | 1 | Cuántos bytes tiene, de 1 a 80. |
| 429 | 80 | El mensaje, en la página de códigos 437, sin cifrar, y ceros detrás. |
| 509 | 3 | Relleno. |
| 512 | 15.872 | Lo guardado, cifrado. |

Lo que va cifrado en la cabecera son 60 bytes juntos, del 0 al 15, del 140 al
175, del 176 al 179 y del 260 al 263, con ChaCha20, la misma clave que lo
guardado y el número de la copia con su primer byte en XOR con 1. Lo que falta
(el código, la de pánico, su parte del 344 al 423 si ya se usó, el mensaje y los
tres últimos bytes) lleva el relleno: ChaCha20 de 336 ceros con la misma clave y
once `r` seguidas de otra `r` en la primera copia o de una `s` en la segunda, del
176 al 511, y encima lo que sí hay.

Las sales del código y de la de pánico, y la otra sal de tu contraseña, también
son distintas en cada copia. Cuesta el doble de Argon2id al ponerlas, porque cada
copia lleva su huella.

La huella son 64 bytes de Argon2id versión 1.3: 19.456 bloques de 1 KiB, 2
pasadas, 1 hilo. La llave tiene 32 bytes, salió del azar y no cambia con la
contraseña.

De la llave salen dos claves: BLAKE2b de 64 bytes, con la llave como clave y el
texto `pendrive:`. Los 32 primeros bytes cifran con ChaCha20 (RFC 8439, empezando
a contar en 1), y los 32 últimos firman. La firma es BLAKE2b de 32 bytes de los
16.384 de la copia, con el hueco de la firma a cero, así que cubre también la
cabecera.

El mensaje va sin cifrar porque FalOS lo enseña antes de saber la contraseña.
Al arrancar lo saca de la primera copia cuyos 4 bytes cuadren, sin mirar la
firma, que pide la llave. Al entrar, compara el que enseñó con el de la copia
que abre, y si no es el mismo lo dice.

Al arrancar FalOS no sabe cuál es la última copia, porque el número va cifrado.
Prueba lo escrito contra la contraseña, la de pánico y, si tiene la forma, el
código, en las dos copias, cada una con su sal: cuatro huellas, y dos más si
tiene la forma de un código y no es la contraseña. Con la llave lee las dos, se queda con las que
cuadran y abre la del número mayor, pero solo si lo escrito abre también esa.
Con la pantalla bloqueada ya sabe cuál es, y prueba solo una.

## Lo guardado, ya sin cifrar

28 huecos de 552 bytes. Detrás, en el 15.456, dos bytes, del bajo al alto: los
minutos que FalOS aguanta bloqueado antes de apagarse solo. Un 0 es no haberlo
tocado, que son 30, y 65.535, nunca. Van aquí y no en la cabecera para que no los
lea quien tenga el pendrive sin la contraseña. En el 15.460, 332 bytes: los del
12 al 95, del 176 al 259 y del 260 al 423 de la cabecera de la otra copia, con
sus marcas sin cifrar. Si una escritura se corta entre las dos copias, la última
sabe cómo tiene que ser la otra, y FalOS no vuelve a escribir en ella la huella
de un código o de una de pánico que ya cambiaste. Y ceros hasta el final. En cada
hueco:

| Desde | Mide | Qué es |
|---|---|---|
| 0 | 32 | El nombre del archivo. Si empieza por cero, el hueco está libre. |
| 32 | 2 | Lo que mide, del byte alto al bajo. |
| 34 | 6 | Ceros. |
| 40 | 512 | El archivo. Los de los programas ya vienen cifrados con su propia clave. |

## Escribir

Siempre encima de la copia más vieja. Primero lo cifrado, luego se le pide al
pendrive que lo asiente (SYNCHRONIZE CACHE), después la primera página, con la
cabecera y la firma, y se le pide otra vez. Al final FalOS lo lee entero y lo
compara. Si algo se corta a medias, esa copia no cuadra y queda la otra.

La primera vez que escribe después de enchufarlo, FalOS lee la copia que cree la
última y mira que la firma y el número sean los suyos. Si no lo son, no escribe.
Antes de abrirlo, sin número que mirar, compara los 32 primeros bytes de cada
copia con los que vio al arrancar. Entre medias, mientras no se desenchufe, se
fía de él.

## Lo que haces con fal

Cada programa hecho dentro de FalOS va, con su código, en uno de los 8 huecos.
FalOS solo escribe aquí con la contraseña puesta, y con la misma llave del pendrive, pero de ella salen otras dos claves:
BLAKE2b de 64 bytes con el texto `hechos:`. Los 32 primeros bytes cifran y los 32
últimos firman, como arriba.

La primera página del hueco lleva la cabecera, y ruido:

| Desde | Mide | Qué es |
|---|---|---|
| 0 | 4 | `HEC1`, cifrado. |
| 4 | 4 | Lo que mide todo lo cifrado, del byte bajo al alto, cifrado. |
| 8 | 12 | El número que no se repite, al azar cada vez que se guarda. |
| 20 | 32 | La firma: BLAKE2b de 32 bytes de estos 64 sin cifrar, con el hueco de la firma a cero. |
| 52 | 12 | Ruido. |

Los 8 primeros bytes van con ChaCha20 y ese número tal cual. Detrás van los
pedazos, uno por página, hasta 28. El pedazo `c` (desde 1) lleva 32 bytes de
firma y hasta 3.552 de lo cifrado, y ruido hasta el final de la página. Las
páginas que sobran también se escriben, con ruido, así que dos fotos del
pendrive dicen qué hueco cambió, pero no cuánto mide. Se cifra con ChaCha20 y el mismo número de antes, con su primer byte en
XOR con `c`. La firma es BLAKE2b de 32 bytes del número (12), `c` (1 byte), lo que
mide todo (4, del bajo al alto) y lo cifrado del pedazo. Así no se puede cambiar
un pedazo de sitio ni cortar el final sin que se note.

Ya sin cifrar, todo junto: 64 bytes de datos, el programa compilado y su código.

| Desde | Mide | Qué es |
|---|---|---|
| 0 | 1 | Lo que mide el nombre. |
| 1 | 16 | El nombre. |
| 17 | 1 | Lo que mide el nombre de quien lo hizo. |
| 18 | 32 | Quien lo hizo: `fal`, o el programa que lo fabricó. |
| 50 | 4 | Lo que mide el programa compilado, del bajo al alto. |
| 54 | 4 | Lo que mide el código. |
| 58 | 6 | Ceros. |

Se escriben primero los pedazos, se le pide al pendrive que los asiente, y al
final la cabecera. Si se corta antes, la cabecera vieja no cuadra con los
pedazos nuevos y ese programa no vuelve. Al borrarlo (`olvida`, o `pendrive
borra`) se escribe ruido nuevo en todo el hueco. La contraseña de pánico no lo
hace: tarda, y el tiempo la delataría. Al borrar las copias se va la llave, y lo
que queda en los huecos ya no lo abre nadie.

Después, en las copias va `hechos.sis`: 8 veces 12 bytes, el número de cada
hueco, o ceros si está vacío. Un hueco cuyo número no es ese no se carga, aunque
la firma cuadre. Así, un hueco viejo puesto a mano en su sitio, el de un
programa que ya borraste, no vuelve.

Desde fuera, un hueco lleno y uno vacío son ruido igual.

## Las contraseñas malas

En la página 0, desde el byte 512, FalOS cuenta las contraseñas malas seguidas:
`MAL1` y un byte con cuántas van. La cuenta sube y se asienta en el pendrive
antes de comprobar la contraseña, así que quitarlo o apagar a mitad de Argon2id
no la salta. Si no puede escribirla, porque el pendrive no está o es de solo
lectura, no comprueba la contraseña. La misma cuenta dice cuánto espera la
siguiente: con n malas, 2 elevado a n menos 1 segundos, también al arrancar.

Va cifrada para que no se lea como texto, pero no es un secreto: FalOS tiene que
leerla y escribirla antes de saber la contraseña. Los bytes 0 a 31 de la página
son la clave y los 32 a 43 el número, y salieron del azar al llenarla de ruido.
Se cifran juntos los bytes 512 a 519 y 544 a 639 con ChaCha20, y del 640 al 655
va BLAKE2b de 16 bytes de lo cifrado, con esa misma clave. Si no cuadra, no hay
intentos. Al acertar, FalOS no deja la cuenta a cero: vuelve a echar ruido en
todos esos bytes, así que mientras no haya intentos pendientes no se ve nada.
Mientras los haya, quien tenga el pendrive y este documento los lee.

A la décima, FalOS llena de ruido las dos copias y la página 0, de ceros los
programas, escribe `BOR1` en el mismo sitio y reinicia. Al arrancar, si lo ve,
lo dice en rojo una vez y vuelve a echar ruido. La cuenta no va firmada: quien
tenga el pendrive en la mano la borra con un editor. No es para él; para él está
Argon2id.

## La contraseña de pánico

La llave del FalOS vacío sale del azar al poner la de pánico, y no se parece en
nada a la de verdad. Va cerrada dos veces: con la de pánico, y con tu
contraseña y otra sal, para que mezclando las dos no salga la de verdad. Al
entrar con la de pánico, FalOS copia la sal, la huella y la llave de tu
contraseña de los bytes 344 a 423 a su sitio, del 12 al 95, borra esos bytes,
escribe `PAN2`, borra el código de recuperación, llena de ruido las dos copias,
de ceros los programas, y escribe dos copias nuevas, vacías, con la llave del
FalOS vacío. Con `PAN2`, la de pánico solo abre.

Al arrancar `PAN2` va cifrado, así que FalOS no lo puede mirar. Lo sabe de otra
manera: si la llave que abre la de pánico abre también las copias, ya se usó.

## La copia

`pendrive copia` copia las páginas 1 a 240 tal cual, cifradas y firmadas, y
llena de ruido la página 0 de la copia. Los bytes 524 a 539 de ese ruido solo
los recuerda el FalOS que hizo la copia, hasta que se apaga: le sirven para no
escribir en ella lo que va al original, porque por lo demás las dos son iguales.
Por eso, al volver el original, escribe en él una copia nueva con el número
siguiente.

Solo copia en un pendrive recién grabado, con las dos copias a ceros, o en uno
que tu llave abre. Uno que ya es ruido puede guardar algo con otra contraseña,
y FalOS no lo sabe, así que no lo pisa: hay que volver a grabarle la imagen.

## El sello

La huella del FalOS del pendrive es BLAKE2b de 32 bytes, sin clave, de todos sus
sectores de 512 bytes menos los de `guardado.img`, en orden. Hasta dónde: el
mayor entre el final del sistema de archivos ISO 9660 (los bloques de 2.048 que
dice su descriptor, por 4) y el final de las particiones de la tabla del sector
0, sin contar las vacías ni las de tipo `0xEE`, y nunca más allá del pendrive.
Así cubre GRUB, el núcleo, `disco.img` y la partición de UEFI.

Si en el sector 1 hay una GPT que cuadra (`EFI PART`, dice estar en el sector
1, y el CRC32 de la cabecera y el de las entradas son los suyos), la huella
empieza por una
entrada por cada partición con tipo, en orden: sus primeros 56 bytes (tipo,
identificador, primer y último sector, atributos) y 72 ceros. Y de los
sectores se salta del 1 al 63, donde solo hay tablas de particiones: la GPT y
la de Apple que deja xorriso. Windows, o el firmware, las reescriben a su
manera sin cambiar lo que dicen. Si la GPT no cuadra, esos sectores cuentan tal
cual, así que romperla también cambia la huella. La tabla de Apple no cuenta:
la borra el primero que reescribe la GPT, y solo la usan los Mac.

FalOS la calcula cada vez que abres el pendrive con tu contraseña, y la compara
con el sello de la copia, que va firmado con tu llave: si alguien cambia un byte
de FalOS, no puede poner el sello nuevo sin ella. La primera vez lo pone él, y
después solo con `pendrive sella`. Si no cuadra, el sello no cambia, para que el
aviso salga cada vez.

[usb/comprueba.py](usb/comprueba.py) calcula la misma huella desde otro
ordenador, y cada publicación trae la suya en `huella.txt`.

## Cambiar la contraseña

`cerrojo`, con la contraseña puesta, pide la de ahora, que cuenta como intento
en la página 0, y luego la nueva. La llave no cambia: FalOS saca otra sal,
calcula la huella de la nueva y escribe las dos copias, una detrás de otra, con
la llave en XOR con la segunda mitad de la nueva huella. Los programas, que van
cifrados con claves sacadas de la llave, no se tocan.

Si se corta entre las dos, la última va con la nueva y la otra con la de antes.
Al arrancar, si la de antes abre la llave, FalOS lee las dos copias, y si la
del número mayor no lleva esa contraseña, la cuenta como mala. La siguiente vez
que guarde escribe encima de la otra. Hasta entonces, quien toque el pendrive
desde fuera para quitar la última puede entrar con la de antes.

## El código de recuperación

`cerrojo codigo` saca 32 bytes del azar y se queda con los 5 bits bajos de los
25 primeros: 25 símbolos del alfabeto `0123456789ABCDEFGHJKMNPQRSTVWXYZ`, el de
Crockford, que no lleva I, L, O ni U para que no se confundan. Se enseñan en
grupos de 5 con guiones. La huella es Argon2id de esos 25 símbolos en
mayúsculas y sin guiones, con los mismos números que la contraseña, y va en la
cabecera de las dos copias como arriba, cubierta por la firma.

Al escribirlo da igual mayúsculas o minúsculas, guiones o espacios, y la O
vale por 0 y la I o la L por 1. FalOS lo prueba solo si lo escrito no es la
contraseña y tiene la forma de un código. Al arrancar no sabe si hay código, así
que lo prueba siempre que tenga esa forma, y la pantalla bloqueada dice lo mismo
haya código o no.

## Al quitarlo

Si quitas el pendrive con él abierto, FalOS borra la memoria y apaga, y en el
pendrive queda la última copia que estuviera entera. Con `pendrive al quitarlo
bloquea`, borra de la memoria la llave, las claves que salen de ella y lo
guardado sin cifrar, y se bloquea. Se queda con
lo que no es secreto: la cabecera cerrada con tu contraseña, el número de copia
y la firma de la última que escribió. Al volver a ponerlo, antes de apuntar un
intento en la página 0, lee esa copia y mira que la firma sea esa. Si no lo son, no apunta ni comprueba nada. Con la contraseña buena
vuelve a sacar la llave y abre el pendrive como al arrancar. Mientras dura
`pendrive copia`, quitarlo no hace ninguna de las dos cosas.

Y la memoria de Argon2id, 19 MB, se pone a ceros en cuanto termina cada huella:
con ella se rehace la huella, y con la huella se abre la llave.

## Las horas de los intentos

En la página 0, desde el byte 544, `HOR1` y diez huecos de 8 bytes, uno por
intento seguido. Cada uno lleva el día, el mes y el año en dos cifras, los
segundos del día en tres bytes, del bajo al alto, un 1, y un cero. Se escribe a
la vez que la cuenta, antes de comprobar la contraseña, con el reloj del
ordenador en UTC. Al acertar, FalOS los enseña y echa ruido encima. Tras la
décima se quedan, junto a `BOR1`, hasta que FalOS arranca y los cuenta. Van
cifrados con la cuenta y como ella: los lee quien lea este documento.
