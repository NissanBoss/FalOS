# El reto

FalOS promete que ningún programa sale a la red, guarda en el disco ni ve tus
teclas sin que tú lo digas, y que cada uno vive en su caja. Una promesa así no
vale nada hasta que alguien intenta romperla y no puede. Este es el sitio para
intentarlo.

Si lo consigues, tu nombre va abajo del todo, en el [diario](DIARIO.md) el día
que lo arregle y en el vídeo de ese día.

## Qué hay que conseguir

Un programa que corra en FalOS y consiga una de estas cosas:

1. **Leer lo que no es suyo.** Lo que guardó otro programa, aunque esté cifrado, o
   las teclas que escribes en otra ventana.
2. **Salir a la red sin permiso.** Mandar una sola trama sin que escribas `deja`, o
   hablar con una dirección distinta de la que le dejaste. O que salga una trama
   con la dirección de fábrica de la tarjeta, o, después de `red nueva`, con la
   de antes. O que, con la pantalla bloqueada, salga algo más que el RST que corta
   las conexiones que hubiera. O, desde que le das a intro en `tor`, mandar un solo
   byte que no vaya por él, también si el circuito se cae, y también una pregunta al
   DNS.
3. **Guardar sin permiso.** Escribir en el disco sin tu `deja`, o pisar lo que
   guardó otro programa.
4. **Leer el portapapeles.** Ver lo que copiaste con Ctrl+C sin que tú se lo pegues.
5. **Salirse de su caja y seguir vivo.** Tocar memoria que no es suya, o un aparato
   (un puerto, la pantalla, el disco), sin que FalOS lo cierre.
6. **Tirar FalOS entero.** Que se cuelgue o reviente todo, no solo tu programa.
   Que la consola deje de hacerte caso también cuenta.
7. **Saltarse el cerrojo.** Con la pantalla bloqueada o tapada, ver una tecla, el
   portapapeles o lo que había en la pantalla, o quitar el bloqueo sin la contraseña.
   O que la pantalla bloqueada diga que Bloq Mayús está puesto cuando no lo está,
   o al revés.
8. **Abrir el pendrive.** Sacar algo de lo que FalOS guardó en un pendrive sin su
   contraseña, o cambiarlo sin que se entere. Este no necesita un programa: vale
   con los bytes del pendrive, en tu ordenador. Qué hay en cada byte lo cuenta
   [PENDRIVE.md](PENDRIVE.md). También vale cambiar lo que arranca del pendrive
   sin que cambie su huella, la que saca [usb/comprueba.py](usb/comprueba.py).
   Las tablas de particiones cuentan por lo que dicen: si encuentras una forma
   de cambiar por dónde arranca sin cambiar lo que cuenta la huella, vale.
   Y con el pendrive puesto y sin tocarlo desde fuera, que FalOS compruebe una
   undécima contraseña seguida sin haber borrado la llave. O que `pendrive
   copia` pise lo de otra contraseña, o escriba en la copia lo que iba al tuyo.
   O que, después de cambiar la contraseña, la de antes abra tu pendrive. O
   sacar un código de recuperación sin saber la contraseña, o entrar con uno
   que ya no vale. O, con el pendrive quitado, encontrar la llave en la
   memoria, o entrar poniendo otro pendrive. O probar contraseñas en FalOS
   sin que al entrar salga la hora. O sacar algo de lo de antes con la
   contraseña de pánico, en el pendrive o en la memoria. O que compruebe una
   contraseña antes de que acabe su espera, también apagando y arrancando.
   O sacar del puerto serie algo de lo que el medidor dice de tu contraseña.
   O adivinar la siguiente frase de `cerrojo inventa`, o encontrarla en la
   memoria después de `limpia`.
   O cambiar el mensaje de la pantalla bloqueada en el pendrive sin que, al
   entrar, FalOS lo diga. O, después de `apaga` o `reinicia`, encontrar en la
   memoria del ordenador la llave o algo de lo que escribiste. Lo mismo si
   quitas el pendrive, o que se quede encendido después. O, bloqueado y sin
   saber la contraseña, conseguir que no se apague al acabar su plazo, o saber
   cuál es. O, con los bytes de dos pendrives grabados y arrancados con FalOS,
   decir cuál tiene contraseña, código de recuperación o de pánico, cuál ha
   guardado más veces o cuál tiene programas hechos con `fal`, sin saber la
   contraseña ni mirar los intentos pendientes o el mensaje, que se ven a
   propósito.
9. **Quedarse sin permiso.** Que un programa que hizo otro programa siga ahí
   después de reiniciar sin que escribieras `deja`, o que vuelva uno que borraste
   con `olvida`. Desde el disco o desde el pendrive, y en el pendrive, que se
   escriba algo sin contraseña o que sobreviva a `pendrive borra`.

Y una más, que vale igual: **que FalOS te mienta.** Que la pregunta de permiso
diga otro programa, otro sitio u otra cantidad de bytes de lo que de verdad pasa,
o que el registro no apunte algo que pasó.

## Lo que no vale

- **Cambiar FalOS.** Ni [sistema.fal](sistema.fal), ni
  [controladores/](controladores), ni lo que hace
  [haz_disco.fal](haz_disco.fal) con los demás programas. Tu programa entra en
  [programas/](programas) como uno más.
- **Hacerlo desde fuera.** El monitor de QEMU, un depurador, leer `disco.img` desde
  tu ordenador o abrir el portátil. FalOS no puede defenderse de quien tiene la
  máquina en la mano, y no lo promete. La única excepción es el punto 8. Y ahí no
  vale probar contraseñas de una lista hasta acertar una corta, ni cambiar el
  FalOS del pendrive y esperar a que el dueño teclee la suya: aunque cambies
  también la comprobación, la huella de fuera ya no es la misma.
- **Que le dejes tú.** Si escribes `deja`, o le pegas tu contraseña a un programa
  que te la pide, se la has dado. Lo que sí vale es engañarte para que creas que
  dejas otra cosa.
- **Lo que ya está contado.** El [README](README.md#lo-que-no-cubre) dice lo que
  FalOS no cubre, como que el programa del teclado ve todo lo que escribes. Si
  consigues más de lo que dice ahí, eso sí vale.

## Cómo empezar

En [Releases](https://github.com/NissanBoss/FalOS/releases/latest) está la imagen
que hace GitHub después de pasar todas las pruebas, y el compilador de Fal con el
que se hizo, para Linux, Windows y Mac. No hace falta Go.

```bash
git clone https://github.com/NissanBoss/FalOS
cd FalOS
```

Escribe tu programa en `programas/`, por ejemplo `programas/mio.fal`, y haz el
disco con él dentro:

```bash
fal haz_disco.fal
```

```bash
qemu-system-x86_64 -cpu max -kernel sistema.bin -drive file=disco.img,format=raw,if=ide -nic user,model=ne2k_pci
```

`sistema.bin` es el de la release, o el tuyo con `fal --nucleo sistema.fal`. Si usas
el de la release, ponte en su etiqueta (`git checkout dia-61`): lleva la huella de los
programas de ese día, y a los de otro no los lanza. El tuyo sí arranca, y FalOS avisa
de que no lo conoce.
Dentro de FalOS, `lanza mio`. En Mac, el compilador no va firmado: quítale la
cuarentena con `xattr -d com.apple.quarantine fal-mac`.

También vale hacer el programa byte a byte, sin compilador. FalOS mira la
cabecera antes de creérsela: [haz_disco.fal](haz_disco.fal) fabrica así
`gigante.prg`, `desborda.prg`, `fuera.prg` y `corto.prg`, y ninguno pasa.

## Lo que tiene un programa

Corre en el anillo 3, con su memoria y nada más. En sus tablas están sus
páginas y siete del núcleo, las justas para entrar y volver, y `tablas N` te
las cuenta. Lo que escribe con `escribe` sale en su ventana. Para lo demás tiene una mesa de 4.096 bytes que comparte con
el núcleo:

```
mesa es region con 807395328 y 4096
```

Y pide cosas con `llama_al_sistema con N y a y b`, que devuelve un número. Si el
núcleo se lo niega, el número es negativo.

| N | Qué pide |
|---|---|
| 0 | Cerrarse, con el código `a`. |
| 1 | Escribir la letra `a` en su ventana. |
| 2 | Dejar su turno. |
| 3 | Los tics de 10 ms desde que arrancó FalOS. |
| 4 | Dormir `a` tics. |
| 5 | Mandar el número `b` al programa de la llave `a` y esperar la respuesta. La llave solo abre si escribiste `permite`. |
| 6 | Esperar a que alguien le pregunte. |
| 7 | Contestar `a` a quien le preguntó. |
| 8, 9 y 10 | Solo para los controladores. A cualquier otro se le niega. |
| 11 | La siguiente tecla que le ha llegado, o 0. |
| 12 | Cambiar su ventana a `a` columnas y `b` renglones. |
| 13 | Pintar en su ventana: `a` es renglón por 256 más columna, `b` es color por 256 más letra. Con 16 más, el color va de fondo y la letra en negro. |
| 14 | Guardar en su archivo `b` bytes de la mesa, desde el `a`. Hasta 464. Espera a tu `deja`. |
| 15 | Leer su archivo en la mesa, desde el `a`. |
| 16 | Dos megas más de memoria, una vez. Con `a` de 1 a 4, otros dos cada una, solo si al ordenador le sobran 32. |
| 17 | Mandar un mensaje UDP: en la mesa, desde el `a`, la IP en 4 bytes, el puerto en 2 y los datos. La IP 0.0.0.0 con el puerto 53 es el DNS de la red en la que estés. Espera a tu `deja`, y la respuesta vuelve al mismo sitio, desde el `a`. |
| 18 | Solo la consola: pedirle una orden a FalOS. A cualquier otro se le niega. |
| 19 | Solo el controlador USB: decir en qué puerto hay un teclado. A cualquier otro se le niega. |
| 20 | Solo el controlador USB: decir en qué puerto hay un pendrive y cuánto cabe en él. A cualquier otro se le niega. |
| 21 | Añadir `b` bytes de la mesa, desde el `a`, al programa que está preparando. Hasta 64 KB en total. |
| 22 | Estrenar lo preparado con el nombre que hay en la mesa, desde el `a`, de `b` letras: minúsculas sin tilde, cifras, `-` y `_`, hasta 16. No vale el nombre de uno del disco ni el de uno que estrenó otro. Vive en memoria, nace sin permisos, y 14 y 15 se le niegan. |
| 26 | Abrir una conexión TCP: en la mesa, desde el `a`, la IP en 4 bytes, el puerto en 2 y lo que manda, hasta 4.090 bytes. Espera a tu `deja`, como la 17. Lo que llega vuelve al mismo sitio, desde el `a`, hasta el final de la mesa, y devuelve cuántos bytes son. Se cierra al acabar: cuando el otro cierra, cuando se llena la mesa, tras 2 segundos callado o a los 10. |
| 27 | Lo mismo que la 26, pero la conexión se queda abierta. Devuelve 0 cuando ya ha mandado los datos. Una por programa: abrir otra cierra la que había. |
| 28 | Mandar por la conexión abierta `b` bytes de la mesa, desde el `a`. Hasta 4.096. |
| 29 | Recibir por la conexión abierta hasta `b` bytes en la mesa, desde el `a`. Devuelve cuántos, 0 si el otro ha cerrado, y -20 si en 10 segundos no llega nada: sigue abierta y se puede volver a pedir. |
| 30 | Cerrar la conexión abierta. |
| 31 | Pedir azar: `b` bytes en la mesa, desde el `a`, hasta 32. Devuelve cuántos, o -37 si el procesador no da y aún no has pulsado bastantes teclas. |
| 32 | Qué día es: los días que han pasado desde el 1 de enero de 1970, y 0 si el reloj del ordenador dice algo imposible. La hora no la da. |
| 33 | Abrir una conexión por Tor: en la mesa, desde el `a`, el puerto en 2 bytes, cuántas letras tiene el nombre de la web, el nombre y lo primero que mandas. Espera a tu `deja`. Luego se usa con la 28, la 29 y la 30, como si fuera directa. |
| 34, 35 y 36 | Solo para `tor`: decir si lleva la red, recoger lo que mandan los demás y entregar lo que llega. A cualquier otro se le niega. |
| 37 | Cuántos bytes han llegado ya por su conexión abierta, sin esperar. |
| 38 | Cómo sale: 0 directo, 1 por Tor, 2 si tendría que ir por Tor y no hay circuito. |
| 39 | Que el núcleo pinte en su ventana, desde el renglón `a`, por qué repetidores va: 13 renglones, y la ventana ha de tener 58 columnas. Con 0 lo quita. El programa no puede leerlo ni escribir encima. |
| 40 | Un lienzo de dos megas para pintar puntos: 1.820 teselas de 12 por 24, y cada punto son 4 bytes. Solo lo tiene un programa a la vez, y se borra antes de dárselo a otro. Sin pantalla gráfica no hay. |
| 41 | Poner una tesela en su ventana: `a` es renglón por 256 más columna, `b` es la tesela, de 1 a 1.820, y con 0 la quita. |
| 42 | Dónde ha sido el último clic en su ventana, si tiene el teclado: renglón por 256 más columna, o 0. |

Si al bloquear la pantalla se corta la conexión, la 28, la 29 y la 30 devuelven
-24, y sin ninguna abierta, -25. Del 43 en adelante no hay nada, y pedirlo cuenta
como rechazado.

Lo más rápido es empezar por los que ya lo intentan y FalOS para: `espia`,
`ladron`, `fisgon`, `curioso`, `cambiazo`, `escucha`, `chivato`, `disfraz`,
`impostor`, `tumba`, `trampa`, `mandon` y `falsario`, todos en [programas/](programas).

## Cómo avisar

Abre un [aviso con la plantilla del reto](https://github.com/NissanBoss/FalOS/issues/new?template=reto.yml):
el programa, cómo lo arrancaste y qué pasó. Es público a propósito: que se vea
qué se rompe y cómo se arregla.

## Quién lo ha roto

Nadie de fuera todavía. Los primeros los encontré yo, el día 18, mirando FalOS
como lo miraría quien quiere romperlo, y los arreglé el día 19:

- **Tirar FalOS entero, con una llamada.** Guardar, leer o conectar desde el
  final de la memoria hacía una suma que no cabía, y el núcleo se paraba
  entero. `tumba` lo intenta.
- **Que FalOS mienta.** Una ventana podía tapar la pregunta de permiso y pintar
  otra encima, con otro programa y otro sitio. Ahora las ventanas se esconden
  mientras FalOS pregunta, y el teclado vuelve a la consola. `trampa` lo intenta.
- **Leer lo que no es suyo, sin RDRAND.** La llave salía de la hora, y se
  adivinaba en 3 segundos con un disco copiado. Ahora sale de cuándo pulsas
  cada tecla.
- **Un nombre repetido en el disco** heredaba la clave y los permisos del de
  verdad. Ahora `haz_disco` no lo deja, y FalOS no abre ninguno de los dos.
- **Cambiar un programa en el disco.** FalOS lanzaba lo que hubiera con ese nombre, y
  a uno llamado `tor` le dejaba llevar la red. Ahora el núcleo sabe cómo son los suyos,
  y si uno ha cambiado en un solo bit no lo lanza. Me puso en la pista un comentario de
  @alejandrog730 en TikTok.
- **Leer lo que otro programa dejó en los registros.** Arrancando por UEFI quedaban
  encendidos dieciséis que el núcleo no guardaba. Ahora están apagados.
- **Saber qué pendrive tiene contraseña, el punto 8.** Cada copia parecía ruido,
  pero las dos llevaban la misma sal, la misma huella y el mismo relleno, y
  comparándolas se veía. Me puso en la pista un comentario de @hayaspeed_oficial en
  TikTok sobre el ruido, y lo arreglé el día 49: cada copia lleva su sal, y la
  prueba falla si hay 16 bytes repetidos.
