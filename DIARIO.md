# Diario de FalOS

Un día, un paso. Lo más nuevo, arriba.

## Día 61: nadie te cambia un programa

![FalOS se niega a lanzar tor: no es el que venía con FalOS, ha cambiado en el disco](capturas/dia-61.png)

**Lo que hay.** El núcleo lleva dentro la huella de sus 30 programas. Cada vez que lanzas uno la
calcula otra vez, y si ha cambiado un solo bit no lo lanza, te lo dice en rojo y lo apunta en el
registro. En la foto, alguien ha cambiado `tor` por otro programa. Uno que no venga con FalOS
arranca igual, en su caja, pero avisa de que no lo conoce.

Hoy no tocaba nada nuevo: tocaba buscar por dónde entrar.

**Lo que se aprende.** Que una caja no dice quién hay dentro. FalOS ya encerraba a cada programa,
así que uno cambiado no podía leerte nada. Pero hay un nombre que manda más que los demás: al que se
llama `tor` le deja llevar toda la red. Bastaba con cambiarlo en el disco para que `web` creyera que
salía por Tor y saliera por donde quisiera el otro. Y habría seguido poniendo "por Tor".

La huella se calcula sobre lo que ya está copiado en la memoria del programa, no sobre lo que hay en
el disco. Si no, se podría cambiar justo después de mirarlo.

Me puso en la pista **alejandrog730**, que preguntó en TikTok qué pasa si alguien cambia a dónde
apunta el índice del disco. Pasaba esto.

**Lo que falló.**

- **Dos programas compartían registros sin saberlo.** El núcleo guarda los del procesador al pasar de
  uno a otro, pero arrancando por UEFI quedaban encendidos dieciséis más, los de SSE, que no guardaba
  nadie. Uno podía leer lo que el anterior dejara ahí. FalOS no los usa, así que ahora se apagan, y con
  ellos los de la coma flotante. Por BIOS ya venían apagados, y por eso no lo había visto.
- **El contador de ciclos estaba a la vista.** Es el reloj más fino que hay, y sirve para espiar
  midiendo cuánto tarda otro. Ahora pedirlo cierra el programa.
- **Dos intros seguidos mandaban tu contraseña sin cifrar.** `web` avisa y pide un segundo intro, pero
  si lo pulsabas dos veces sin querer valía como respuesta. Ahora tiene que pasar un segundo.
- **Mirar `web` tardaba dos segundos en el emulador.** He escrito en código máquina el corazón de
  BLAKE2b, dentro de Fal, y ahora es una décima.

**Lo que queda.** Quien pueda cambiar también el núcleo puede cambiar la lista. En el pendrive eso lo
nota la huella que va firmada con tu contraseña; en un disco suelto, nada. Y dos programas que se
pongan de acuerdo aún pueden pasarse algo midiendo el tiempo, más despacio que antes. Está en
[lo que no cubre](README.md#lo-que-no-cubre).

## Día 60: buscar en internet

![web ha buscado volcanes activos en el .onion de DuckDuckGo y enseña los primeros resultados](capturas/dia-60.png)

**Lo que hay.** Escribes palabras en `web` en vez de una dirección, y las busca. La foto es una
búsqueda de verdad en DuckDuckGo, por Tor. Eliges un resultado, le das a intro y se abre.

Y se pueden rellenar los formularios de cualquier web: texto, contraseñas, casillas, listas y
sus botones.

**Lo que se aprende.** Que un formulario es la primera cosa de `web` que manda algo tuyo. Hasta
ayer solo pedía. Por eso, al llegar a una casilla, abajo pone a qué web irá lo que escribas y si
va sin cifrar, y hasta que no lo mandas no sale nada. Hay dos maneras de mandarlo:

- **En la dirección.** Es lo que hace un buscador, y sirve para guardar el enlace. Para una
  contraseña es malísimo, porque se queda escrita en el historial y en los registros del
  servidor. Si una web lo pide así, `web` se niega.
- **Dentro.** Es lo que hace una compra. Mandarlo dos veces puede ser comprar dos veces, así
  que `web` no lo repite nunca él solo: ni al volver atrás, ni si se corta, ni aunque la web le
  diga que lo mande a otro sitio.

Los buscadores tienen además un truco: sus enlaces no llevan a la página, llevan al buscador, que
apunta cuál has pulsado y luego te manda allí. El destino va escrito dentro del enlace, así que
`web` lo lee y va derecho.

También he cambiado una idea. `web` no decía qué navegador era, y creía que eso era lo más
discreto. Era al revés: casi nadie lo calla, así que callarlo te señala, y Wikipedia ni abría.
Ahora dice lo mismo que todos los Tor Browser, y Wikipedia abre.

**Lo que falló.**

- **Mandaba una respuesta de más.** De los botones redondos solo se puede elegir uno. Si la web
  traía dos marcados, `web` mandaba los dos. Un navegador manda el último.
- **Se comía los saltos de línea.** Si la web dejaba escrito un texto con varias líneas de cierta
  manera, llegaban como una sola.
- **Volver atrás podía enseñar otra página.** Si lo que mandabas contestaba en la misma dirección
  de antes, `web` las confundía.
- **Una lista con miles de opciones lo dejaba pensando** al pulsar una letra. La recorría entera
  por cada opción.

Para cazar los de ese tipo hay una prueba nueva: inventa páginas con formularios al azar, pulsa
todos sus botones y mira que lo que manda cada uno sea letra por letra lo que mandaría un
navegador. Van miles. También le da cientos de páginas rotas a propósito, y no se cae.

**Lo que queda.** No hay cookies: puedes mandar tu usuario y tu contraseña, pero la página
siguiente ya no sabe quién eres. No hay JavaScript, y no manda archivos. Y el buscador es de
otros: por Tor no sabe quién eres, pero sí qué buscas. Está todo en
[lo que no cubre](README.md#lo-que-no-cubre).

## Día 59: `web` pulsa enlaces y enseña fotos

![web en FalOS con la foto de un atardecer en Yellowstone dentro de la página, y debajo los tres repetidores de Tor por los que ha venido](capturas/dia-59.png)

**Lo que hay.** Con el tabulador vas de enlace en enlace y con intro lo abres. También vale
el ratón. La flecha izquierda vuelve a la página de antes. Y las fotos salen dentro de la
página, en el sitio donde estaban, pero solo si las pulsas. La de arriba es de la web del
parque de Yellowstone, por Tor.

Hasta hoy, `web` te enseñaba un enlace y tenías que copiar la dirección a mano.

**Lo que se aprende.** Que pulsar un enlace es fiarse de quien lo escribió. El texto puede
decir una cosa y llevar a otra, así que al elegirlo `web` te enseña abajo a dónde va de
verdad, antes de abrirlo. Con el ratón igual: el primer clic te lo dice y el segundo lo
abre. Si es otra web, FalOS te vuelve a pedir permiso.

Con las fotos es peor, porque un navegador normal las baja sin que hagas nada. Cada una es
un aviso a un servidor, que muchas veces ni es el de la página, de que estás ahí mirando.
De eso viven las imágenes de un solo punto: no están para que las veas. `web` pone
`[Imagen: lo que dice que es]` y no pide nada hasta que la pulsas. Las de un punto ni las
nombra.

Una foto es también lo más raro que `web` se traga de un desconocido. Para abrir un JPEG hay
que seguir las instrucciones que trae dentro, y de ahí han salido fallos famosos en
navegadores y en móviles. Aquí lo lee `web`, en su caja y sin permisos: no toca la pantalla,
le da los puntos al núcleo y es él quien los pone, solo dentro de su ventana.

**Lo que falló.**

- **Una dirección larga engañaba.** Si no cabía, `web` enseñaba el principio. Y una como
  `banco.example.com.cosas.otra-web.example` empieza por el banco y es de otra gente. Ahora,
  si no cabe, lo que se ve es de quién es.
- **Pulsar en una página sin enlaces habría cerrado `web`.** Contaba del primero al último, y
  sin ninguno Fal cuenta hacia atrás, del uno al cero. Lo vi repasando el código, no en las
  pruebas, así que ahora también está en las pruebas.
- **El punto se caía solo.** Si un enlace acababa justo al final del renglón, su coma o su
  punto bajaba al siguiente. Cada palabra tenía un solo color, y la coma no era del enlace.

También arreglé dos cosas de ayer. Si un `.onion` no contesta, `web` lo intenta otra vez por
otro camino sin que se lo pidas. Y casi todos los signos que salían como `?`, las comillas
raras, las flechas o el euro, salen ya con lo más parecido que hay en la letra de FalOS.

Para probarlo, un programa lee la pantalla letra a letra mientras pulsa los enlaces de una
web de mentira, y apunta qué le llega al servidor: nada que no hayas pulsado. Las fotos se
miran punto por punto y se comparan con las de otro lector, y los enlaces con los de Python.
Y a las dos cosas les da cientos rotas a propósito: `web` dice que no la entiende y sigue.

**Lo que queda.** Solo lee PNG, JPEG y GIF. Muchas webs ya usan WebP, y ahí `web` te lo dice
y no la pide. No hay JavaScript ni formularios, así que no puedes buscar nada ni entrar en
una cuenta. Está todo en [lo que no cubre](README.md#lo-que-no-cubre). Lo siguiente son
los formularios, y con eso, buscar.

## Día 58: `web` abre los `.onion`

![web abre la página .onion de Tor Project: contesta 200, por Tor y cifrada hasta él, y es quien dice ser porque su dirección es su llave](capturas/dia-58.png)

**Lo que hay.** Escribes una dirección `.onion` en `web` y se abre. La de la foto es la de
Tor Project, en la red de verdad. Son webs que solo existen dentro de Tor: no tienen una
dirección a la que llegar, y tampoco saben quién las visita.

**Lo que se aprende.** Con una web normal, alguien tiene que decirte que es ella: un
certificado y las 107 autoridades de Firefox. Aquí no hace falta nadie. Esas 56 letras tan
feas son su llave pública, así que si quien contesta puede firmar con ella, es él. Por eso
son tan feas: nadie las elige, salen de la llave.

Llegar es más raro. `web` y el `.onion` nunca se buscan el uno al otro:

1. Con la dirección, `tor` calcula en qué seis repetidores ha dejado escrito por dónde se le
   avisa. Cambian cada día, y se lo pide sin que ellos sepan qué web es.
2. Elige otro repetidor cualquiera y le pide que haga de punto de encuentro.
3. Avisa al `.onion` por uno de sus puntos de entrada: "te espero ahí", cifrado con su llave.
4. Él llega al punto por su propio camino de tres repetidores, y se juntan.

Son seis repetidores entre los dos, y el del medio no sabe quién es ninguno. Lo que pasa
por él va cifrado desde FalOS hasta el `.onion`, aunque la dirección empiece por `http`.

Para calcular esos seis hacen falta los datos de casi todos: unos siete mil repetidores.
`tor` se los baja solo cuando está quieto, no cuando pides la página. Es más rápido, y
además el primer repetidor, que sabe quién eres, no ve pasar esa descarga justo cuando
abres un `.onion`.

**Lo que falló.**

- **`tor` ya no cabía, ni iba a caber nunca más.** El tope por programa es de 1,875 MB y
  ocupaba 1,72 antes de empezar. Miré qué había dentro y más de la mitad eran avisos de
  error repetidos: cada vez que un programa toca un elemento, el compilador de
  [Fal](https://github.com/NissanBoss/Fal) dejaba escrito allí mismo todo lo que podía ir
  mal. Ahora está una sola vez. El `tor` de ayer pasa de 1,72 MB a 735 KB, y el sistema
  entero, de 4,1 MB a 1,7, con las mismas comprobaciones que antes.
- **Una dirección imposible pasaba por buena.** Hay unas pocas llaves que no son de nadie, y
  con ellas cualquiera puede hacerse pasar por el dueño. `tor` comprobaba la suma de la
  dirección, que estaba bien, y seguía. Ahora las rechaza sin preguntar nada.
- **Le avisaba al primero de que ibas a un `.onion`.** En la primera versión, los datos de los
  siete mil se bajaban al pedir la página. Funcionaba, pero era como levantar la mano.

Para probarlo, un Tor de verdad publica dos `.onion` en una red de prueba, uno abierto y
otro que pide llave. FalOS entra en el primero, y con el otro, con uno que no existe, con
uno mal escrito y con uno que se apaga, dice qué pasa y no se queda colgado. Y las
cuentas se comparan con las mismas hechas en Python, también con datos bien firmados
pero escritos con mala idea.

**Lo que queda.** La primera vez tarda, y los `.onion` que piden llave no se abren. El Tor
oficial se protege mejor de quien intente averiguar tu primer repetidor a base de repetir
encuentros, y FalOS aún no. Está contado en [lo que no cubre](README.md#lo-que-no-cubre).
Lo siguiente es que `web` se pueda usar sin escribirlo todo: pulsar los enlaces, y las
imágenes.

## Día 57: `web` te dice por dónde vas

![La portada de web con el camino entero: este ordenador, los tres repetidores con su dirección y lo que sabe cada uno, y la página](capturas/dia-57.png)

**Lo que hay.** Abres `web` y lo primero que ves es tu camino: los tres repetidores, su
dirección y qué sabe cada uno de ti. Si no vas por Tor, también lo dice. Y si el circuito
se cae, cambia solo, sin que toques nada.

Al abrir una página, la portada deja sitio, pero el camino se queda en el borde de abajo
de la ventana. Cada web va por otros dos repetidores, y ahí se ve. Para volver a la
portada, borra la dirección y pulsa intro.

**Lo que se aprende.** Lo natural era que `tor` le contase el camino a `web` y que `web`
lo pintase. Pero entonces `web` sabría cuál es tu primer repetidor, que es el que sabe
quién eres. `web` es quien lee lo que manda gente que no conoces: es el peor sitio donde
guardar eso.

Así que lo pinta el núcleo. `web` solo le dice en qué renglón lo quiere, y no puede leerlo
ni escribir encima. Tú lo ves y el programa no.

**Lo que falló.**

- **El núcleo no se fiaba de nadie.** `tor` le daba el camino y él lo rechazaba siempre.
  Había escrito mal la comprobación de la dirección, y ninguna le parecía buena.
- **La portada prometía un camino que ya no servía.** Si cerrabas `web` a medio conectar,
  `tor` tiraba ese camino, pero en la portada seguía puesto como el siguiente. Ahora se
  borra en cuanto deja de valer.
- **El borde decía "por Tor" cuando ya no.** Al volver a la portada se quedaba puesto el
  camino de la última página, también después de salir directo. No lo pilló la prueba: lo
  vi en las fotos. Ahora la prueba lo mira.
- **El borde se podía salir de su ventana.** Si un programa abría una página y luego encogía
  la ventana, el camino se pintaba igual de largo, encima de lo que hubiera al lado. Lo
  encontré releyendo el código. Ahora, al cambiar de tamaño, se borra.
- **La tabla del [reto](RETO.md) se había quedado vieja.** Decía que de la llamada 33 en
  adelante no había nada, y llevan días ahí. Ya están todas, con la de hoy.

Para probarlo, tres Tor de verdad montan su red y cada uno pregunta a su propio DNS. Así se
sabe por cuál ha salido cada página, y tiene que ser el que dice el borde. Y un programa
hecho para eso intenta taparlo, cambiarlo por otro y sacarlo de su ventana: no puede.

**Lo que queda.** Si el camino de la portada no contesta, `tor` prueba por otro, y el bueno es
el que sale en el borde. Eso dice por dónde ha ido la página, no que sea de fiar. Y un
programa puede dibujar en su propia ventana un camino inventado: lo que no puede tocar es
el borde ni la barra de arriba. Lo siguiente son los `.onion`.

## Día 56: `web` sale por Tor

![web pregunta a la página de Tor si llega por Tor. Contesta que sí, y la dirección que ve es la del tercer repetidor de la ventana de tor](capturas/dia-56.png)

**Lo que hay.** `web` ya navega por el circuito. Abres `tor`, le dejas conectarse, y
desde ahí cada página da tres saltos antes de llegar. Le he preguntado a
check.torproject.org, que es la página de Tor para mirar esto, y contesta
`"IsTor":true` con la dirección del tercer repetidor. La nuestra no la ve.

Y desde que pulsas intro en `tor`, **nada más sale directo**. Ni otro programa, ni un
`ping`, ni la pregunta al DNS. Si el circuito se cae, `web` no abre nada: mejor quedarse
sin internet que salir a la vista sin enterarte. Para volver a lo de antes hay que
cerrar `tor` y escribir `red directa`.

**Lo que se aprende.** Lo fácil era que cada programa prometiera ir por Tor. Pero una
promesa se rompe con un fallo, y los programas de FalOS no son de fiar, tampoco los
míos. Así que lo hace cumplir el núcleo, que es quien manda las tramas.

`web` y `tor` son dos programas en dos cajas, y entre ellos hay un conducto de 4 KB que
lleva el núcleo. Con https, por ahí pasan bytes ya cifrados: `tor` sabe a qué web vas,
pero no qué lees. Y cada web va por otros dos repetidores, para que quien esté al final
de un camino no sepa qué miras en otro.

El nombre de la web tampoco se pregunta desde aquí. Lo busca el tercero. Si lo
preguntara `web`, el DNS de tu casa sabría adónde vas y todo lo demás daría igual.

**Lo que falló.**

- **Se quedaba esperando a repetidores que no contestan.** En mi red de prueba todo iba
  bien. En la de verdad, la primera vez que un repetidor se calló, `tor` esperó por él
  más de dos minutos, y mientras tanto no se abría ninguna otra página. Ahora cada salto
  tiene siete segundos, y si un camino no llega, prueba solo hasta otros dos.
- **`tor` volvió a no caber.** Pasaba de 1,75 MB por programa. El tope sube a 1,875, y
  ya no puede subir mucho más.
- **Elegía salidas que no sirven para todo.** Ayer bastaba con que dejaran salir a las
  webs cifradas. Ahora tienen que dejar también las que no, o la mitad de las direcciones
  viejas no abrirían.
- **Algunas letras salían en blanco.** `web` pintaba la à o la ê con dibujos que la
  pantalla no tiene. Lo vi en la lista de idiomas de la página de Tor. Ahora pone la a y
  la e.
- **Una dirección `.onion` se iba de paseo.** FalOS aún no sabe abrirlas, pero `web` lo
  intentaba igual: por Tor le contaba el nombre al tercer repetidor, y sin Tor, al DNS de
  casa. Ese nombre no tiene que salir de aquí. Ahora dice que no sabe y no pide nada.

Para probarlo, tres Tor de verdad montan su red en el ordenador de las pruebas y FalOS
abre páginas por ella, cifradas y sin cifrar, una de 700 KB. Luego les quito la vida a
los tres, bloqueo la pantalla, lanzo programas que intentan salir y hago `ping`. Se
graba todo lo que sale por el cable: solo hay tramas hacia el primer repetidor.

**Lo que queda.** Esto esconde tu dirección, no te hace invisible. `web` no se parece al
Tor Browser, y quien se fije sabe que eres FalOS. Si te juegas algo, usa el
[Tor Browser](https://www.torproject.org). Lo siguiente es que `web` tenga una portada
que diga por dónde vas sin mirar otra ventana.

## Día 55: tres repetidores, y ninguno lo sabe todo

![La ventana de tor con el circuito entero: este ordenador y debajo los tres repetidores, con su dirección y lo que sabe cada uno. El tercero nos ve llegar desde la dirección del segundo](capturas/dia-55.png)

**Lo que hay.** `tor` ya llega a tres. Del mapa de ayer elige otros dos repetidores y
alarga el circuito por dentro, primero hasta uno y luego hasta el otro. Para
comprobarlo le pregunta al tercero desde dónde nos ve llegar, y contesta con la
dirección del segundo. La nuestra no la tiene. **`web` todavía no pasa por ahí**, así
que navegar con FalOS sigue sin esconderte.

**Lo que se aprende.** El primero sabe quién eres y el tercero sabe adónde vas. Eso
solo sirve si no son de la misma persona, así que nunca coge dos de la misma familia ni
de la misma red. El sorteo lleva los pesos que votan las autoridades: a quien tiene más
ancho le toca más, y las salidas, que son pocas, se guardan para salir.

Había un sitio por donde se escapaba todo. Para alargar el circuito hacen falta los
datos de cada repetidor, y esos datos se los pides al primero. Si le pides los de dos,
ya sabe tu camino entero antes de empezar. Así que `tor` sortea 48 salidas y 15 de los
de en medio, pide los de todos a la vez, en el orden del mapa, y no dice cuáles va a
usar. Si le faltan más de la cuarta parte, cuelga: podría estar callándose los buenos
para que solo queden los suyos.

Cada salto tiene sus claves. Lo que le mandas al tercero va cifrado tres veces, y cada
uno quita una capa. De ahí la cebolla.

**Lo que falló.**

- **Escribir mientras la pantalla subía podía parar FalOS.** Es antiguo, y la descarga
  del día 54 lo lleva. La consola pillaba el cursor en la fila 26, que no existe, y
  FalOS se paraba en rojo. Lo encontró una prueba que falló una vez y a la siguiente no.
  En vez de repetirla hasta que saliera verde, la forcé hasta que fallara siempre. Hay
  otra prueba nueva que lo provoca a propósito. Si tienes una descarga anterior, cambia
  a la de hoy.
- **Tres pruebas decían «todo bien» con máquinas caídas.** Solo contaban los fallos que
  esperaban. Al ordenador se le acabó la memoria, dos máquinas de cuatro no arrancaron, y
  salió verde igual. Ahora, si falta una, la prueba falla.
- **La dirección del segundo a veces no era la del segundo.** Muchos repetidores se
  hablan por IPv6, y entonces el tercero contesta con la otra dirección que tiene. La
  ventana además cortaba las largas. Las busqué en el mapa una a una y eran las suyas.
- **Un repetidor podía dejar a FalOS esperando.** Tor manda a veces celdas de relleno, y
  si llegaba una justo delante de la buena, la buena se quedaba sin leer hasta que
  llegara algo más.

Para probarlo, tres Tor de verdad montan su red en el ordenador de las pruebas y le
hacen el circuito a FalOS. Luego, 22 casos con repetidores inventados: uno que contesta
por el siguiente, otro que cambia las llaves, otro que corta para que elijas a los
suyos. Las llaves, el sorteo y la elección se comparan con los de Python.

**Lo que queda.** Que `web` salga por el circuito. Ahí es donde empieza a servir.

## Día 54: el mapa de Tor, comprobado

![La ventana de tor con el repetidor theTorDoor: Tengo un circuito con él; Tengo el mapa: 9986 repetidores, 3012 con salida; Lo firman 9 de las 9 autoridades de Tor. Debajo, en amarillo, que aún no te esconde](capturas/dia-54.png)

**Lo que hay.** `tor` ya no cuelga al presentarse. Le pide al repetidor que abra un
circuito, y por dentro se baja el mapa de la red: hoy, 9.986 repetidores, 3.012 de
ellos con salida a internet. Antes de creérselo comprueba quién lo firma. **Sigue sin
esconderte**: el circuito tiene un repetidor, y hacen falta tres.

**Lo que se aprende.** El mapa te lo da un desconocido, y si pudiera cambiarlo te
llevaría por donde él quisiera. Por eso no manda el que lo da, sino quien lo firma:
nueve autoridades, llevadas por gente distinta, que votan cada hora qué repetidores
hay. FalOS trae apuntadas las nueve y pide la firma de cinco. Con cuatro no le vale,
aunque las cuatro sean buenas.

Son 3,6 MB de texto que llegan comprimidos en 0,87. Un programa de FalOS solo puede
pedir 2 MB de memoria, así que el mapa nunca está entero: lo descomprime a trozos, lo
lee línea a línea y lo va olvidando. En el emulador tarda unos 40 segundos.

Dentro del circuito va todo cifrado otra vez, con AES. Eso, SHA-1 y la descompresión
están escritos en Fal, en `tor` y sin permisos.

**Lo que falló.**

- **`tor` no cabía.** Con lo de hoy pasaba del tope de 1,75 MB. La culpa era del
  compilador de Fal: si traías un archivo para usar una función, metía todas. Ahora
  solo mete las que llamas, y con eso `web` ha pasado de 1,5 MB a 1,1.
- **Tres fallos que no salían con el mapa bueno.** Las piezas daban lo mismo que
  Python con los datos de verdad, y me fiaba. Luego les di miles de casos rotos: SHA-1
  se equivocaba con algunos largos, la descompresión no entendía una de las tres
  formas de comprimir, y una letra rara en una firma cerraba el programa.

Para probarlo, tres Tor de verdad montan una red en el ordenador de las pruebas, votan
su propio mapa, y FalOS se lo pide y lo da por bueno. Luego, repetidores que mienten de
23 maneras: cambian un repetidor después de firmar, firman con llaves de otros, dan el
mapa de anteayer. Con todos cuelga y dice por qué. Y con tres de los de verdad, los
tres bien.

**Y es Navidad.** Del 24 de diciembre al 6 de enero, Fal sale con gorro al arrancar.

![El arranque de FalOS, con el cernícalo de Fal y un gorro de Navidad](capturas/dia-54-navidad.png)

**Lo que queda.** Alargar el circuito: elegir otros dos repetidores de ese mapa y
llegar a tres.

## Día 53: FalOS llama a la puerta de Tor

![La ventana de tor con el repetidor jolt: Me he conectado, Va cifrado, Hablamos Tor versión 5, Es él, no hay nadie en medio, Nos hemos presentado. Debajo, en amarillo, que aún no te esconde](capturas/dia-53.png)

**Lo que hay.** Un programa nuevo, `tor`. Elige al azar uno de los 183 repetidores
que se sabe, le llama, comprueba que es él y se presentan los dos, en el idioma de
Tor. Y cuelga, porque esto es solo la puerta: **todavía no esconde nada**. El
repetidor ve tu dirección, y para que nadie sepa a la vez quién eres y adónde vas
hacen falta tres en fila.

**Lo que se aprende.** En la web, una autoridad responde por cada certificado. Un
repetidor de Tor se firma el suyo él mismo, así que lo que vale es su llave, y hay que
saberla de antes. La lista es la que trae el propio Tor para arrancar, y la llave de
cada uno la he sacado de lo que publica él mismo, comprobando que lo firma quien dice
esa lista.

Al conectar, el repetidor enseña dos papeles. En uno, su llave de siempre da por
buena otra que cambia cada poco. En el otro, esa segunda firma la huella del cifrado
de ahora mismo. Si alguien se pone en medio, puede copiar los papeles, pero su
cifrado es otro y la huella no sale. Las firmas son Ed25519, escritas en Fal, y todo
corre en `tor`, sin permisos. El núcleo no ha cambiado en nada.

**Lo que falló.**

- **La regla de ayer no servía aquí.** En `web`, si un certificado caduca hoy no
  vale. Los de los repetidores duran un par de días, así que siempre hay alguno en su
  último día, y habría colgado a gente buena. `tor` acepta el que caduca hoy y
  rechaza el que caducó ayer.
- **El disco se quedó pequeño.** `web` y `tor` pesan millón y medio de bytes cada uno
  y no cabían con lo demás. Ha pasado de 4 MB a 6.
- **La descarga del día 52 salió tarde.** GitHub se quedó seis horas instalando QEMU,
  hasta que lo cortó. Ahora tiene un límite y lo intenta tres veces.

Para probarlo hay un Tor de verdad en el ordenador de las pruebas, que apunta en su
registro si el saludo de FalOS le vale. Le vale. Luego, uno en medio y 16 repetidores
que mienten, cada uno en una cosa: con todos cuelga y dice por qué. Y con seis de los
de verdad, los seis bien.

**Lo que queda.** Pedirle a ese primer repetidor que abra un circuito, que es lo que
hace falta para llegar a tres. También bajarse el mapa de Tor, porque la lista es de
hoy y no se pone al día sola.

## Día 52: `web` ya sabe con quién habla

![La ventana de web con https://fal-lang.org abierta: Contesta 200, 75643 bytes, cifrada, y en verde: Es quien dice ser. Lo firma ISRG Root X1](capturas/dia-52.png)

**Lo que hay.** Donde ayer ponía en amarillo que aún no comprobaba nada, hoy pone
en verde quién responde por la web. Si el certificado es de otra, ha caducado o no
lo firma nadie conocido, `web` lo dice, corta y no llega a pedir la página: quien
esté en medio no se entera ni de cuál querías. No hay botón de «continuar de todas
formas».

**Lo que se aprende.** Cifrar no sirve de mucho si cifras con el que no es. El
certificado es un papel que dice «esta llave es de fal-lang.org», firmado por
alguien, que a su vez trae otro papel firmado por otro, hasta llegar a uno que ya
conoces. FalOS conoce a 107, sacados de la lista de Firefox. Y con el papel no
basta, porque lo puede enseñar cualquiera: el servidor tiene que firmar además la
conversación de ese momento con la llave del papel.

Las cuentas son RSA y dos curvas, P-256 y P-384, con SHA-256, 384 y 512. Son números
de hasta 4.096 bits, y los de Fal son de 64, así que van a trozos de 26. Todo corre
en `web`, sin permisos, como ayer. Para saber si algo ha caducado hace falta la fecha,
y ahí está lo único nuevo del núcleo: la llamada 32 dice qué día es, y la hora no.

**Lo que falló.**

- **Una caducada de Google coló.** Google tiene webs mal a propósito para probar
  esto, y una caducada salía en verde. Había caducado ese mismo día, dos horas
  antes, y como `web` no sabe la hora, daba por bueno el último día entero. Ahora es
  al revés: si caduca hoy, no vale.
- **Las curvas solo salían bien con la memoria limpia.** Dos huecos se usaban sin
  poner a cero. La prueba no lo vio porque siempre empezaba de cero; ahora llena la
  memoria de basura antes de cada cuenta.
- **FalOS se negó a cargar `web`.** Con todo esto pasó de 0,9 MB a 1,5, y un programa
  no podía ocupar más de uno. El tope ha subido a 1,75.

Para probarlo le he dado papeles buenos, falsos y con los bytes revueltos, y ninguno
estropeado ha colado. También se los he dado a otra biblioteca, para ver en qué no
coincidíamos.

**Lo que queda.** Un certificado se puede anular antes de que caduque, si alguien
roba la llave, y eso `web` no lo mira. La lista es la de Firefox del 16 de noviembre
y no se pone al día sola. Tampoco hay TLS 1.2. Y lo siguiente es empezar con Tor.

## Día 51: https, y siete fallos míos menos

![La ventana de web con https://fal-lang.org abierta: Contesta 200, 72533 bytes, cifrada, y en amarillo que aún no comprueba que sea quien dice ser](capturas/dia-51.png)

**Lo que hay.** `web` abre páginas cifradas. Escribes `https://fal-lang.org`, le
dejas, y llega entera por TLS 1.3. Quien esté en medio ve con quién hablas, pero no
qué página pides ni qué te contestan, y si cambia un solo bit por el camino, `web`
lo tira y te lo dice. Lo que todavía no hace es mirar el certificado, así que no
sabe si quien contesta es quien dice ser, y lo pone en amarillo en cada página.

**Lo que se aprende.** Ninguno de los dos manda nunca la llave. Cada lado saca un
número al azar, manda el resultado de una cuenta con él, y con el suyo y el del
otro los dos llegan al mismo secreto; quien solo mira ve las dos mitades y no puede
juntarlas. Son cuatro piezas: X25519 para eso, SHA-256 para sacar las llaves,
ChaCha20, que ya estaba, para cifrar, y Poly1305 para notar si algo ha cambiado.
Todo va dentro de `web`, que no tiene permisos. El núcleo no sabe que existe el
TLS: solo le da el azar, con una llamada nueva, la 31, y le pasa los bytes. Si
alguien encuentra un fallo ahí, se lleva la ventana del navegador y nada más.

**Lo que falló.** Ayer le pasé un chequeo de seguridad a FalOS, y salieron siete
fallos, todos míos:

- **Se podía cambiar por dónde arranca el pendrive sin que cambiara su huella.** Era
  justo lo que el punto 8 del reto decía que valía. La tabla de particiones dice en
  qué sector está; si miente, el ordenador la rechaza y usa la de repuesto, que la
  huella no cuenta. FalOS y `usb/comprueba.py` la daban por buena. Hacía falta tener
  el pendrive en la mano.
- **Le dejabas guardar una cosa y guardaba otra.** Dos copias de un programa, una
  pide permiso para guardar 74 bytes y, mientras contestas, la otra lo cambia por
  uno de 900. Ahora, si ha cambiado, te vuelve a preguntar.
- **`olvida` podía decir otro nombre.** Borraba el bueno, pero un programa podía
  colar el suyo en la pantalla y en el registro.
- **El programa del disco veía el código de lo que haces con `fal` antes de
  cifrarse.** El README decía que no. Ahora se cifra en una página del núcleo, y a
  él solo le llega ruido.
- **`web` preguntaba al DNS siempre con el mismo número.** Eso ayuda a quien quiera
  contestar antes que el DNS de verdad. Ahora es al azar, el puerto sale de 64.512
  y no de 16.384, y la respuesta tiene que repetir la pregunta.
- **Si se iba la luz justo en la décima contraseña mala, la llave seguía en el
  pendrive.** No entraba nadie, pero estaba. Ahora, al arrancar, acaba de borrarla.
- **El invitado que entraba detrás de ti veía a quién dejas guardar siempre,** y
  cuántos archivos tienes. Lo de dentro no, que va cifrado.

Y cinco pequeños. Entre ellos, que si el generador de azar del procesador se queda
repitiendo lo mismo, FalOS ya no se fía de él.

**Lo que queda.** Los certificados: sin ellos, quien se meta en medio puede hacerse
pasar por la web. Es lo de mañana. Tampoco hay TLS 1.2, así que las webs que solo
saben ese no se abren, y los enlaces siguen sin pulsarse. Después, Tor.

## Día 50: la primera página web de la historia, abierta en FalOS

![La ventana de web con la primera página web de la historia: Contesta 200, 2450 bytes, sin cifrar, World Wide Web, y sus enlaces en azul](capturas/dia-50.png)

**Lo que hay.** Una conexión TCP ya se puede quedar abierta: el programa manda y
recibe por ella lo que haga falta, no solo 4 KB, y la cierra cuando acaba. Son
cuatro llamadas nuevas, de la 27 a la 30, con el permiso de siempre. Y `web` es
ahora un navegador de solo texto: escribes la dirección, te pregunta si le dejas,
y pinta la página. La primera que abrí es la primera que hubo, la de Tim
Berners-Lee, que sigue en info.cern.ch/hypertext/WWW/TheProject.html.
Al servidor no le dice ni qué navegador es ni en qué idioma lees, solo qué página
quiere. Si bloqueas la pantalla, FalOS corta todo lo que hubiera abierto, y
mientras está bloqueado no sale ni entra nada.

**Lo que se aprende.** Con la conexión de ayer, FalOS se quedaba esperando dentro
de la llamada hasta tenerlo todo. Con una abierta no puede: tiene que seguir
atendiendo al teclado mientras un servidor se lo piensa. Ahora lo que llega va a
una bolsa de 16 KB por conexión, la consola la vacía cuando no tiene otra cosa que
hacer, y al otro lado se le dice cuánto sitio queda. Si el programa no recoge, el
servidor espera. Al cerrar, la bolsa se pone a cero.

**Lo que falló.** Repasando lo de hoy salieron fallos de los gordos, y no son de
hoy: llevaban semanas ahí. El peor: cualquier programa, sin ningún permiso, podía
tumbar FalOS con una sola llamada. Le pides el trozo de código número 4 trillones,
FalOS lo multiplica por 4.000 antes de mirar si existe, el número no cabe y se para
todo. El día 18 me pasó lo mismo con otra llamada, y aun así se me escapó esta. Por
eso ahora hay un programa, `martillo`, que hace todas las llamadas con números
imposibles, y una prueba que lo lanza cada vez.

Otro: si cerrabas un programa con la x justo mientras FalOS le estaba guardando algo
o conectándolo a la red, su memoria se soltaba a mitad y FalOS seguía usándola: un
programa cerrado podía despertarse sin memoria y tumbar el sistema entero, o
mandar un paquete después de muerto. Forzándolo en el peor momento, el FalOS de
ayer se reinicia. Ahora la memoria de un programa no se suelta mientras FalOS lo
atiende, y uno cerrado ni despierta ni manda. Hay una prueba que lo cierra justo
ahí.

Y dos de los que solo pasan si el reloj corta en el momento justo. Al dar una
página de memoria, FalOS miraba si estaba libre y luego la apuntaba; si en medio
entraba otro programa pidiendo, los dos se llevaban la misma. Y si dos copias de un
programa cambiaban y leían a la vez algo hecho en FalOS, una podía leer páginas ya
soltadas, y el sistema se paraba. Ahora mirar y apuntar es un solo paso, y lo que se
está cambiando no se puede leer. La prueba alarga esos momentos a propósito para que
coincidan.

El último es del bloqueo. Si habías elegido que al quitar el pendrive se bloquee,
que de fábrica apaga, y lo quitabas justo mientras comprobaba tu contraseña para
cambiarla, la pantalla se quedaba bloqueada sin pedirla, y solo se salía
reiniciando. Ahora manda el bloqueo: lo que estuviera a medias se deja y nada cambia.

También salió que una página podía cerrar la ventana de `web` con un número
de 60 cifras; FalOS seguía, pero ya no pasa.

Y grabando versiones viejas para enseñarlas salió uno del día 43. Arrancando con el
comando del README, `apaga` borraba la memoria y se quedaba en una pantalla roja en
vez de apagarse. Entre el sistema y la memoria libre está el disco cuando viaja en
memoria, como en el pendrive; con el disco aparte ahí no hay nada, y FalOS pedía
borrar cero bytes, que no es una región. La prueba del día 43 solo arrancaba de la
otra forma. Ahora arranca de las dos.

Casi todas las webs contestan que vayas a su versión cifrada,
fal-lang.org la primera, y la ventana se quedaba con un 301 que no decía nada.
Ahora `web` lo mira y te dice que esa aún no la sabe abrir. Y el permiso del DNS
se perdía al hablar con el servidor, así que abrir una segunda página volvía a
preguntar lo que ya habías contestado. Ahora ese se recuerda hasta que cierres el
programa, y `permisos` lo enseña.

**Lo que queda.** TLS. Sin él solo se abre la web sin cifrar, que cada vez es menos
y que cualquiera en medio puede leer y cambiar. Los enlaces se ven pero no se
pulsan. Después de TLS viene Tor.

**Y Fal.** Fal ya tiene mascota, un cernícalo que se llama como el lenguaje, y
ahora te recibe al arrancar con mi ThinkPad L450 delante.

![El arranque de FalOS, con el cernícalo de Fal y un portátil](capturas/dia-50-cernicalo.png)

El núcleo no lo dibuja: pone 250 casillas de un color que ningún texto usa, azul
sobre azul, y el programa de la pantalla, que no tiene permisos, pinta en cada
una su trozo. Por eso sube con el texto, las ventanas lo tapan y al copiar no se
lleva letras raras. El texto del arranque también es más corto: el de antes no
cabía, y la primera línea se iba por arriba antes de que la leyeras.

## Día 49: TCP, y las dos copias ya no se parecen

![El programa web pregunta al DNS por fal-lang.org y le pide la portada por TCP: llegan 685 bytes, un 301 hacia la versión cifrada](capturas/dia-49.png)

**Lo que hay.** FalOS habla TCP. Un programa abre una conexión con una llamada,
la 26, con el mismo permiso que UDP: te pregunta a qué dirección y puerto, y
solo con tu `deja` sale el primer paquete. Manda hasta 4 KB, recibe lo que
quepa en su mesa y cierra. `web` pide la portada de fal-lang.org y GitHub le
contesta, por TCP, que vaya a la versión cifrada: es el primer paso del camino a
Tor. Y un arreglo: el pendrive guardaba dos copias con la misma sal, la misma
huella y el mismo relleno, 24 trozos de 16 bytes iguales en el mismo sitio de
cada una. En un pendrive que solo es ruido eso no pasa nunca, así que
comparándolas se sabía que tenía contraseña, justo lo que el punto 8 del reto
decía que no se podía. Ahora cada copia tiene su sal y su relleno, y no
comparten ni 16 bytes.

**Lo que se aprende.** TCP cabe en unas 300 líneas si se hace de una vez:
abrir, mandar, recibir y cerrar dentro de la misma llamada, sin conexiones que
se queden abiertas. Lo de las copias me lo enseñó un comentario de @hayaspeed_oficial en
TikTok: el ruido, si se repite, se reconoce. El de FalOS no se repite, es
ChaCha20 con una clave al azar, pero buscando repeticiones salieron entre las
dos copias. Las pruebas miraban marcas, ceros y bytes poco al azar, y nunca si
algo salía dos veces. Ahora las 20 que miran el ruido fallan si encuentran 16
bytes repetidos, y con el FalOS de ayer fallan. Se paga en tiempo: al arrancar,
FalOS no sabe cuál es la copia buena hasta tener la llave, así que prueba lo
que escribes en las dos, cuatro huellas de Argon2id en vez de dos.

**Lo que falló.** En la prueba, con 6.000 bytes al otro lado, FalOS se quedaba
con 2.880 y no con los 4.096 que caben. Cuando a la mesa le quedaban menos de
1.460 bytes libres, el servidor esperaba unos 5 segundos antes de mandar un
trozo pequeño, que es lo que manda TCP para no mandar trozos diminutos, y FalOS
daba la conexión por acabada a los 2 de silencio. Ahora, con tan poco sitio, no
cuenta el silencio. Y en las copias, una sal para cada una hacía que FalOS ya no
supiera escribir la otra: si un cambio del código se cortaba entre las dos, la
vieja se quedaba con el de antes. Ahora cada copia lleva dentro, cifrada, la
cabecera de la otra.

**Lo que queda.** Sin TLS, la web cifrada no se abre, y el 301 de GitHub se
queda en eso. Una conexión no pasa de 4 KB ni de 10 segundos, y mientras dura,
la consola espera. Un pendrive de antes de hoy sigue con las dos copias iguales
hasta que vuelvas a poner la contraseña, el código y la de pánico.

## Día 48: los programas también son ruido, y dos fallos menos

![FalOS dice cuántos programas hiciste en el pendrive, y que desde fuera sus huecos son ruido](capturas/dia-48.png)

**Lo que hay.** Los huecos donde van los programas que haces con `fal` ya no se
distinguen: lleno o vacío, un hueco es ruido. La cabecera va cifrada, lo que
sobra de cada página es ruido, y al guardar se escribe el hueco entero, así que
tampoco se sabe cuánto mide. Y hoy tocaba buscar fallos de seguridad en FalOS:
salieron dos, cada uno con su arreglo y una prueba que lo repite. Y la prueba
automática, que en un solo trabajo pasaba ya de tres horas, son ahora catorce
trabajos a la vez: 22 minutos.

**Lo que se aprende.** El primero: los programas iban firmados, pero nada los
ataba al resto del pendrive. Quien guardara una foto del hueco de un programa
podía volver a ponerla después de que lo borraras con `olvida`, y al arrancar
FalOS lo cargaba como tuyo y de hoy. Ahora la copia cifrada lleva el número de
cada hueco, y uno que no coincide no se carga. La prueba hace eso mismo: con el
FalOS de ayer el programa borrado vuelve, con el de hoy no. El segundo: con la
pantalla bloqueada, tu contraseña calculaba una huella de Argon2id y la de
pánico dos, las mismas que una mala. Quien te obliga podía notar que la que le
das tarda como una equivocada. Ahora las tres calculan las mismas, aunque la
primera ya acierte. Lo demás que se puede tocar desde fuera (la red, el USB, el
disco, el portapapeles, la pantalla bloqueada, las llamadas de los programas,
`usb/comprueba.py`) se miró, y aguantó.

**Lo que falló.** El arreglo de los huecos traía otro fallo: borrar uno ahora es
escribir ruido en sus 29 páginas, y la contraseña de pánico borraba los ocho
antes de entrar. 232 páginas de retraso, justo lo que no debe notarse. Ahora la
de pánico no los toca: al borrar las copias se va la llave, y lo que queda en
ellos ya no lo abre nadie. Y en las pruebas, el disco duro trae sus huecos
llenos de espacios, no de ceros, así que "no son ceros" no quería decir
"ocupado".

**Lo que queda.** Dos fotos del pendrive aún dicen qué hueco cambió, aunque no
cuánto mide. Con la de pánico, tus programas se quedan cifrados en el pendrive.
Y se siguen viendo el mensaje de la pantalla bloqueada y los intentos malos.

## Día 47: un pendrive que parece ruido

![FalOS arranca desde un pendrive que es todo ruido y pide la contraseña igual, tenga algo o no](capturas/dia-47.png)

**Lo que hay.** Sin la contraseña, el pendrive de FalOS ya no dice nada de lo
que guarda. La imagen trae `guardado.img` a ceros, al primer arranque FalOS lo
llena de ruido, y desde entonces la cabecera de las dos copias y la página 0
son ruido: sin marcas, sin número de copia, y sin decir si hay contraseña,
código de recuperación o de pánico, ni si hubo intentos. Lo que no hay se
rellena con algo que no cambia al guardar, para que dos fotos del pendrive en
días distintos tampoco lo digan. Hoy es la cabecera; mañana, los huecos de los
programas, que todavía se ven.

**Lo que se aprende.** Si desde fuera no se distingue un pendrive con algo de
uno vacío, FalOS tampoco puede. Así que al arrancar pide siempre la contraseña,
prueba también la de pánico y el código aunque no sepa si existen, y no sabe
cuál de las dos copias es la última hasta tener la llave. Al arrancar, una
contraseña mala cuesta dos Argon2id, haya pánico o no: si costara uno, el tiempo diría
si lo hay. Y `pendrive copia` ya no puede saber si otro pendrive guarda algo de
otra persona, así que solo escribe en uno recién grabado.

**Lo que falló.** La primera versión no compilaba bien: una variable nueva se
llamaba `al_arrancar`, y en Fal las mayúsculas no importan, así que pisaba la
constante `AL_ARRANCAR` con la que la pantalla bloqueada sabe que acaba de
arrancar. Lo avisó el compilador. Y al adaptar la prueba del cambio de
contraseña salió un fallo de diseño: con el número de copia cifrado, si el
cambio se cortaba entre las dos copias, la contraseña de antes volvía a abrir.
Ahora FalOS, antes de aceptarla, mira con la llave cuál es la copia más nueva,
y si no lleva esa contraseña la cuenta como mala.
Al probarlo salió otro: mirar si lo que escribes es un código de recuperación
lo deja reescrito en la memoria, y como ahora se mira en la primera copia, a
la segunda le llegaba otra cosa y la contraseña nueva no entraba. Ahora el
código se prueba después de las dos copias.

**Lo que queda.** Se siguen viendo el mensaje de la pantalla bloqueada, si lo
pones, y los intentos malos mientras no entres, porque FalOS los apunta antes
de saber la contraseña. Y mañana, los huecos de los programas.

## Día 46: una contraseña en palabras

![FalOS inventa una contraseña de seis palabras y dice cuánto costaría sacarla](capturas/dia-46.png)

**Lo que hay.** `cerrojo inventa` te da seis palabras al azar de una lista de
1.024, en castellano y sin tildes, y te dice que probando desde fuera tardarían
365 mil años en sacarla y que costaría 11 mil millones de dólares. No la guarda
ni la saca por el puerto serie. El medidor también dice ahora lo que costaría
cualquier contraseña, y caben hasta 64 letras, no 32.

**Lo que se aprende.** El coste sale fácil: una RTX 4090 se alquila desde unos
0,30 dólares la hora, y las doce del medidor cuestan un dólar cada 1.000
segundos. Y la lista es pública, así que quien ataque también la tiene: una
palabra de ella vale 1.024 intentos, no 20.000. Por eso "perro gato casa" baja
de 2 años a 2 días, y tres palabras de la lista caen en 2 horas por 10 dólares.
Lo que hace buena la frase no son las palabras: es que son seis y que no las
eliges tú.

**Lo que falló.** La primera vez FalOS no llegó ni a la pantalla: el tamaño
nuevo de la contraseña estaba escrito más abajo de la primera línea que lo
usa, y en Fal una constante no vale nada hasta que se llega a su línea. Es la
misma trampa del día 43. Ahora está arriba, con el ancho de la pantalla. Y en
el CI, la prueba del día 44 dijo que, tras quitar el pendrive, "girasol" seguía
en la memoria. Era verdad: es una de las 1.024 palabras, y va dentro del núcleo,
que no se borra porque es el programa. Las pruebas buscan ahora "berenjena", y
antes de empezar comprueban que no esté en el núcleo.

**Lo que queda.** La frase se ve entera en la pantalla, así que quien mire por
encima de tu hombro la lee. Y el medidor solo conoce estas 1.024 palabras: dos
palabras corrientes pegadas le siguen pareciendo mejores de lo que son.

## Día 45: si nadie vuelve, se apaga

![La pantalla bloqueada de FalOS dice cuántos segundos quedan para que se apague si nadie entra](capturas/dia-45.png)

**Lo que hay.** Bloqueado media hora sin que nadie entre, FalOS llena de ceros la
memoria y apaga. Probar contraseñas no alarga el plazo, y el último minuto sale en
la pantalla. `cerrojo apaga 10` lo cambia y `cerrojo apaga nunca` lo quita, y va
en el pendrive, cifrado. Los móviles con GrapheneOS lo hacen a las 18 horas, y los
iPhone a los tres días.

**Lo que se aprende.** Bloquear no es apagar: la llave tiene que seguir en la
memoria para que tus programas sigan guardando. Quien se lleva el ordenador
encendido no necesita la contraseña hoy, le basta con no apagarlo. El plazo le
quita eso. Y recién arrancado no cuenta, porque hasta que entras no hay llave.

**Lo que falló.** La prueba pasaba entera y faltaba lo más tonto. Al mirar la
captura para el vídeo leí lo que lleva ahí desde el día 14: "Intro sin escribir
nada: entrar como invitado". Con un Intro, FalOS dejaba de estar bloqueado y el
plazo se paraba, con restos de lo tuyo todavía en la memoria. Ahora de invitado
sigue corriendo, se avisa al entrar, y la prueba pulsa ese Intro.

**Lo que queda.** Sin contraseña FalOS no se bloquea, así que no hay plazo. Y se
pierde lo que no habías guardado: si dejas algo trabajando, alárgalo antes.

## Día 44: tirar del pendrive apaga

![FalOS dice que si quitas el pendrive borra la memoria y apaga](capturas/dia-44.png)

**Lo que hay.** Tiras del pendrive y FalOS llena de ceros la memoria y apaga, como
Tails. Sin escribir nada, sin contraseña, también con la pantalla bloqueada o
tapada. Hasta ayer se bloqueaba y borraba solo la llave. Si prefieres eso,
`pendrive al quitarlo bloquea` lo deja así hasta que reinicies.

**Lo que se aprende.** Quien tiene que apagar deprisa no tiene tiempo de escribir
una orden, y un pendrive se quita de un tirón. Por eso aquí no hay despedida ni
pregunta: el controlador del USB avisa al núcleo de que el puerto está vacío, y
el núcleo ya no hace otra cosa.

**Lo que falló.** Funcionaba, pero del tirón al apagado pasaban 20 segundos en
QEMU: el borrado de ayer iba número a número por 758 MiB, comprobando cada uno.
Con un segundo de despedida delante, ayer ni me fijé. Ahora pone a cero 4 KB a
mano y los copia con `copia_region`, que es una sola instrucción del procesador
para el trozo entero: segundo y medio. Y cinco pruebas de días anteriores
quitaban el pendrive y seguían usando FalOS; ahora piden antes el modo de ayer.

**Lo que queda.** Si el núcleo o el controlador del USB se han colgado, no se
enteran. Y un cable flojo también apaga.

## Día 43: borrar la memoria al apagar

![FalOS se despide antes de borrar la memoria](capturas/dia-43.png)

**Lo que hay.** Como Tails: al apagar o reiniciar, FalOS llena de ceros la
memoria antes de irse. `apaga` es una orden nueva, y `reinicia` y la décima
contraseña mala también pasan por ahí. Primero una despedida, luego
para los aparatos que escriben en la memoria por su cuenta, borra la imagen de
la pantalla y cada página que ha usado alguien, y lo último, las pilas y las
variables del núcleo. En QEMU con 256 MiB son 246 a cero; el resto es el código
de FalOS y lo de la BIOS.

**Lo que se aprende.** La memoria no se borra al cortar la luz: se va apagando
en segundos, y fría aguanta minutos. Es el ataque de arranque en frío: sacarla
y leerla en otro ordenador. Y el núcleo no puede borrar su propia pila con un
bucle que vive en ella. Así que Fal tiene una instrucción nueva,
`borra_el_nucleo_y_sal`, que lo hace sin pila ni variables y después apaga por
ACPI, con el número que FalOS saca al arrancar de las tablas de la placa.

**Lo que falló.** El primer arranque se paró: "compara numeros, y esto no lo
es". Las variables de apagar estaban escritas junto a sus funciones, en la línea
4800, pero FalOS las usa al arrancar, en la 1245, y en Fal una variable de fuera
vale lo que diga su línea cuando se llega a ella. Ahora van arriba, con las de
ACPI.

**Lo que queda.** Si cortas la luz o FalOS se cuelga, no hay tiempo de borrar
nada. Y quitar el pendrive bloquea, pero no borra. Mañana: quitarlo, como en
Tails, borra la memoria y apaga en el acto.

## Día 42: otra cara en la red, sin reiniciar

![FalOS cambia de dirección MAC con red nueva](capturas/dia-42.png)

**Lo que hay.** Prometí para hoy una dirección MAC al azar en cada arranque, y
al ir a hacerla vi que la Intel ya se la inventaba desde el día 24. Así que hoy
va lo que faltaba: `red nueva` se inventa otra al momento y olvida la IP que te
dio la red, sin mandar ni una trama. La próxima vez que salgas, la red ve un
ordenador que no ha visto nunca. Y la NE2000 tampoco usa ya la de fábrica: su
controlador ni la lee.

**Lo que se aprende.** La dirección MAC es lo que usa una red para reconocerte:
el router de casa, el de la biblioteca o el del bar apuntan qué dirección vino
y cuándo. Si es la de fábrica, es la misma toda la vida de la tarjeta. Los
móviles se inventan una por red desde hace años; un ordenador, casi nunca.

**Lo que falló.** Con la NE2000 y la dirección nueva, el ping dejó de
contestar. La captura lo decía claro: QEMU respondía a la dirección inventada y
la tarjeta lo tiraba. La NE2000 de QEMU solo deja pasar lo que va a su dirección
de fábrica, aunque en sus registros le pongas otra. Ahora esa tarjeta lo coge
todo y es el núcleo quien tira lo que no va a la suya. Y las pruebas de la red
de hace 27 días reconocían a FalOS por esa dirección de fábrica: ahora lo
reconocen por no ser QEMU.

**Lo que queda.** Otra dirección no te hace otro: el `ping` lleva el nombre de
FalOS dentro, y la dirección inventada se nota que lo es. Y la IP pública del
router no cambia.

## Día 41: un mensaje en la pantalla bloqueada

![FalOS bloqueado, con un mensaje para quien lo encuentre](capturas/dia-41.png)

**Lo que hay.** Como en los móviles: `cerrojo mensaje` y una línea tuya, y la
pantalla bloqueada la enseña encima del candado, también al arrancar, antes de
la contraseña. Para quien se encuentre el ordenador. `cerrojo mensaje` sin nada
lo quita, y la contraseña de pánico lo borra con lo demás.

**Lo que se aprende.** Lo que se enseña antes de la contraseña no puede ir
cifrado, porque la llave sale de la contraseña. Pero sí puede ir firmado: el
mensaje está en la cabecera de la copia, dentro de lo que cubre la firma. Antes
de entrar FalOS no la puede comprobar y enseña lo que hay. Al entrar, compara lo
que enseñó con la copia que cuadra, y si alguien lo había cambiado, lo dice.

**Lo que falló.** Para quitar los espacios del final recorría la orden con
`para cada i desde 1 hasta escritas`. Con `cerrojo mensaje` sin nada,
`escritas` es 0, y en Fal ese bucle no se salta: cuenta hacia atrás, 1 y 0. El
núcleo fue a mirar la letra 0 de la orden y se paró. La prueba lo pilló en el
primer arranque; ahora es un `mientras`, que con 0 no entra.

**Lo que queda.** Quien cambie los bytes del pendrive consigue que, hasta que
entres, la pantalla diga lo que él quiera. Y el mensaje lo lee cualquiera que
tenga el pendrive, sin encenderlo.

## Día 40: el medidor de contraseña

![FalOS mide una contraseña nueva y dice cuánto tardarían en sacarla](capturas/dia-40.png)

**Lo que hay.** Al poner o cambiar la contraseña, FalOS te dice si es floja,
regular o buena, y cuánto tardaría en sacarla alguien que copie lo cifrado y
pruebe desde fuera. Si es de las más usadas, te lo dice. Y si prefieres otra,
Intro sin nada al repetirla y no cambia nada.

**Lo que se aprende.** El tiempo sale de un número real: hashcat 7 prueba 1703
contraseñas por segundo con Argon2id de 64 MiB en una RTX 4090. Con los 19 MiB
y dos pasadas de FalOS cuesta unas cinco veces menos, y FalOS cuenta con
100.000 por segundo, una docena de tarjetas así. Y no basta con la longitud:
doce letras iguales salen en nada, y tres palabras con espacios se adivinan por
palabras, no por letras.

**Lo que falló.** El medidor tiene una copia en Python, y la prueba comprueba
que los dos dicen lo mismo. Al pasarle una lista a la copia salieron tres
fallos: una palabra al azar en minúsculas salía al instante, las cifras
contaban como letras, y "Elefante7" le parecía buena por la mayúscula y la
cifra. Ahora una palabra con mayúscula delante y cifras detrás se cuenta como
lo que es.

**Lo que queda.** No tiene diccionario: una palabra corriente sin espacios, o
dos pegadas, le parecen mejores de lo que son. Y no te obliga: si quieres una
floja, la pones.

## Día 39: aviso de Bloq Mayús

![FalOS bloqueado, avisando de que Bloq Mayús está puesto](capturas/dia-39.png)

**Lo que hay.** Con Bloq Mayús puesto, la pantalla bloqueada lo dice debajo de
la contraseña, y se quita al momento cuando lo quitas. En la consola, antes de
pedirte una contraseña, avisa igual. Y la luz del teclado se enciende.

**Lo que se aprende.** Desde el día 30, diez malas borran la llave, y desde
ayer cada una hace esperar el doble. Gastar dos por tener las mayúsculas
puestas ya cuesta algo. El aviso dice lo que FalOS va a escribir, no lo que
marca la luz: el controlador del teclado se lo cuenta al núcleo cada vez que
cambia, desde el teclado de siempre y desde uno USB.

**Lo que falló.** Mirando el teclado vi que FalOS nunca encendía la luz de
Bloq Mayús. En un teclado de los de siempre no la enciende el teclado, sino el
ordenador, con una orden que FalOS no mandaba. Y al dejar la tecla pulsada,
cada repetición la cambiaba otra vez.

**Lo que queda.** En un teclado USB la luz sigue sin encenderse: allí hay que
mandarla por otro camino. El aviso sale igual.

## Día 38: esperas que crecen

![FalOS bloqueado, con la cuenta atrás hasta la siguiente contraseña](capturas/dia-38.png)

**Lo que hay.** Tras cada contraseña mala, la siguiente espera el doble: 1 s,
2, 4, 8... La pantalla bloqueada cuenta los segundos que faltan. Si escribes
antes, FalOS te dice cuándo la mirará y la deja en la cola. Al acertar, vuelve
a 1 s.

**Lo que se aprende.** La espera sale de la cuenta que ya iba en el pendrive,
no de un reloj en la memoria. Así, apagar y volver a arrancar no la salta: al
arrancar con seis malas apuntadas, la séptima ya espera 32 s. Y el intento se
apunta al acabar la espera, no al pulsar Intro, para que apagar mientras tanto
no cuente uno de más.

**Lo que falló.** Fal no distingue mayúsculas, así que la constante
`ESPERANDO` y la variable `esperando`, que ya existía, eran el mismo nombre.
Fal se negó a compilar y lo dijo. Pasó igual con `cifras_de`: era una variable
dentro de otra función.

**Lo que queda.** Quien copie el pendrive prueba en su ordenador sin esperar.
Y arrancando desde el disco no hay pendrive donde apuntar: la cuenta va en la
memoria y apagar la pone a cero.

## Día 37: la contraseña de pánico

![FalOS pone una contraseña de pánico con cerrojo panico](capturas/dia-37.png)

**Lo que hay.** `cerrojo panico` pone una segunda contraseña. Si te obligan a
abrirlo, escribes esa: parece que entra, pero FalOS cierra tus programas, borra
de la memoria y del pendrive todo lo tuyo, y sigue como un FalOS de cero. Desde
entonces, la tuya y la de pánico abren ese FalOS vacío.

**Lo que se aprende.** Lo difícil es que la de pánico no pueda abrir lo de
verdad, ni antes de usarla ni después. Por eso el FalOS vacío tiene su propia
llave, sacada del azar al ponerla, y va cerrada dos veces: con la de pánico y,
con otra sal, con la tuya. Con la misma sal que la de verdad, juntando las dos
saldría la diferencia entre llaves, y con la de pánico, la de verdad.

**Lo que falló.** La primera versión se olvidaba de cuánto mide tu contraseña
entre una pregunta y otra. Aceptaba una de pánico igual que la tuya, y cerraba
la llave vacía para tu contraseña con una vacía. La prueba lo vio: a una igual
que la tuya no contestaba "Tiene que ser otra".

**Lo que queda.** No es invisible: quien mire el pendrive ve que lleva una. Y
contra quien lo copió antes no sirve, porque esa copia sigue abriéndose con la
tuya.

## Día 36: Ctrl+Espacio y la pantalla se tapa

![FalOS con una nota abierta, y la misma pantalla tapada con Ctrl+Espacio](capturas/dia-36.png)

**Lo que hay.** Ctrl+Espacio tapa la pantalla al momento: todo a negro menos la
barra. Otra vez, y vuelve como estaba, sin contraseña. Mientras, los programas
siguen, pero no les llega ni una tecla ni un clic.

**Lo que se aprende.** Hace falta justo porque es menos que bloquear. Nadie
escribe la contraseña cada vez que alguien se sienta al lado, así que si
esconder la pantalla cuesta eso, no se esconde. Y la tecla tiene que atenderla
el núcleo, como Ctrl+C: si le llegara a un programa, podría fingirla o
quedársela.

**Lo que falló.** Hasta hoy, la única forma de esconder la pantalla era
bloquearla, y para volver había que teclear la contraseña con el otro mirando.

**Lo que queda.** Quien se siente delante la destapa con la misma tecla. Es para
el que mira de lejos; para el que se sienta, `bloquea`.

## Día 35: quién intentó entrar, y a qué hora

![FalOS cuenta al entrar que hubo intentos malos con el pendrive y a qué horas](capturas/dia-35.png)

**Lo que hay.** Al entrar, FalOS te dice qué pasó mientras no estabas: cuántas
contraseñas malas probaron con tu pendrive y a qué hora cada una, y cuándo salió
el pendrive y cuándo volvió. Si a la décima se borró todo, al arrancar te dice
también a qué horas fueron.

**Lo que se aprende.** Para que valga aunque se lleven el pendrive a otro
ordenador, la hora no puede quedarse en la memoria: va en el propio pendrive, en
el mismo sitio y en la misma escritura que la cuenta de los diez, antes de mirar
la contraseña. Apagar de golpe no la borra. Y no puede ir firmada, porque FalOS
la escribe antes de saber la contraseña, y sin contraseña no hay llave.

**Lo que falló.** Hasta hoy, "Mientras estaba bloqueado, alguien probó 3
contraseñas" solo contaba lo de este arranque. Si te lo llevaban, lo probaban en
otro ordenador y lo devolvían, no te enterabas.

**Lo que queda.** Quien sepa, borra las horas desde fuera con un editor, como la
cuenta. La hora es la del reloj de ese ordenador. Y lo que se pruebe fuera de
FalOS no deja rastro.

## Día 34: te llevas el pendrive y FalOS se bloquea

![La pantalla bloqueada de FalOS dice que te llevaste el pendrive, que borró la llave y que lo pongas para entrar](capturas/dia-34.png)

**Lo que hay.** Quitas el pendrive y, en el acto, FalOS bloquea la pantalla y
borra de la memoria la llave y lo guardado sin cifrar. Para volver hacen falta
tu pendrive y tu contraseña. Con otro pendrive, aunque lleve el mismo FalOS, ni
siquiera mira la contraseña.

**Lo que se aprende.** Para dejarte volver, FalOS tiene que reconocer tu
pendrive sin la llave, porque la acaba de borrar. Hasta hoy lo reconocía
comprobando la firma, y para eso hace falta la llave. Ahora se acuerda de la
firma de la última copia que escribió, 32 bytes que no son secretos, y la
compara. Otro pendrive no la tiene.

**Lo que falló.** Buscando dónde quedaba la llave en la memoria apareció otro
sitio: los 19 MB que usa Argon2id para comprobar la contraseña se quedaban como
estaban, y con ellos se rehace la huella y se abre la llave sin saber la
contraseña. Desde hoy FalOS los pone a ceros en cuanto termina. Y cambió una
prueba del día 23, que quitaba el pendrive con la pantalla abierta y seguía
usando FalOS: ahora eso bloquea.

**Lo que queda.** Lo que tus programas tienen abierto sigue en su memoria. Y
mientras haces una copia, quitar el pendrive no bloquea, porque es lo que toca.

## Día 33: si la olvidas, un código de recuperación

![FalOS enseña un código de recuperación de 25 letras y cifras en grupos de cinco](capturas/dia-33.png)

**Lo que hay.** `cerrojo codigo` te da un código de 25 letras y cifras. Te lo
enseña una vez, lo apuntas en papel, y si un día olvidas la contraseña lo
escribes en la pantalla bloqueada y entras. FalOS te pide entonces una
contraseña nueva, y lo tuyo sigue ahí.

**Lo que se aprende.** Es el mismo truco que ayer. La contraseña no cifra lo
tuyo, cierra una llave. El código cierra la misma llave por otro lado, como una
segunda cerradura en la misma puerta. FalOS no guarda el código, solo su
huella, así que ni mirando el pendrive se puede sacar. Y es largo a propósito:
una contraseña la eliges tú y puede ser floja; el código sale del azar, y
probarlos todos no acaba nunca.

**Lo que falló.** Hasta hoy, al ponerle contraseña al pendrive, FalOS decía "Si
la olvidas no hay otra forma: ni yo puedo". Era verdad, y era la peor frase del
sistema. Ahora te dice que existe `cerrojo codigo`.

**Lo que queda.** Quien encuentre el papel entra. Y si sacas otro código, el de
antes deja de valer en tu pendrive, pero no en las copias que hiciste antes.

## Día 32: cambiar la contraseña sin perder nada

![FalOS dice que la contraseña está cambiada y que lo guardado y los programas siguen igual](capturas/dia-32.png)

**Lo que hay.** `cerrojo`, con la contraseña puesta, la cambia. Te pide la de
ahora, luego la nueva dos veces, y lo guardado y tus programas siguen ahí. En el
pendrive, la de antes ya no abre nada.

**Lo que se aprende.** Tu contraseña no cifra lo tuyo. Lo cifra una llave al
azar, y la contraseña solo la cierra. Así, cambiarla es volver a cerrar 32
bytes, no volver a cifrar todo el pendrive, que tardaría y, cortado a medias,
dejaría una parte con cada contraseña. FalOS escribe las dos copias del
pendrive con la nueva, una detrás de otra, y si se apaga entre medias entra la
nueva.

**Lo que falló.** Mirándolo, `cerrojo` ya dejaba cambiarla desde el día 12, sin
pedir la de ahora. Con tu pantalla abierta un minuto, cualquiera te ponía otra
y te dejaba fuera de lo tuyo. Ahora pide la de ahora, y una mala cuenta en los
diez intentos, como en la pantalla bloqueada.

**Lo que queda.** La llave es la misma. Si alguien ya la sacó con la de antes,
cambiarla no le quita nada: para eso, `pendrive borra`. Y las copias en otros
pendrives siguen con la de antes hasta que las repitas.

## Día 31: la copia, en otro pendrive

![FalOS dice que la copia está hecha y comprobada, y pide que vuelvas a poner tu pendrive](capturas/dia-31.png)

**Lo que hay.** Ayer, diez contraseñas malas borran lo tuyo. Hoy, `pendrive
copia` lo copia a otro pendrive: lo lee entero, cifrado tal cual, te pide que
cambies de pendrive, lo escribe en el otro y lo vuelve a leer para comparar.
Si pierdes el tuyo, o se borra, arrancas desde la copia y tu contraseña la abre.

**Lo que se aprende.** Una copia perfecta es un problema: FalOS reconoce su
pendrive por lo que hay dentro, y la copia tiene lo mismo. Si la dejas puesta,
podría escribir en ella lo que iba al tuyo, y desde entonces el tuyo sería "una
copia vieja" que no abre. Así que la copia lleva una marca al azar que solo
conoce el FalOS que la hizo, y en cuanto vuelve el tuyo FalOS escribe en él, de
forma que van un paso separados y no se confunden ni después de apagar.

**Lo que falló.** Al probarlo apareció un fallo del día 30: si quitabas el
pendrive y lo volvías a poner con la pantalla bloqueada, FalOS no podía apuntar
el intento y no te dejaba entrar ni con la contraseña buena. Ahora, antes de
apuntarlo, comprueba que es el mismo pendrive.

**Lo que queda.** La copia es de ese momento: lo de después solo va al tuyo
hasta que la repitas. Y tiene que llevar el mismo FalOS grabado.

## Día 30: diez contraseñas y se borra

![FalOS pide la contraseña del pendrive y avisa: van 9 de 10, a la décima borra la llave](capturas/dia-30.png)

**Lo que hay.** Como en un móvil: a la décima contraseña mala seguida, FalOS
borra la llave del pendrive y reinicia. Lo guardado se queda, cifrado, sin
nadie que lo abra. Desde la primera mala, la pantalla del cerrojo dice cuántas
van. Al arrancar después, FalOS cuenta en rojo lo que pasó, una vez.

**Lo que se aprende.** El orden lo es todo. Si FalOS mira la contraseña y
después apunta que era mala, quien la prueba apaga en cuanto ve que falla y la
cuenta no sube nunca. Así que apunta el intento antes, lo asienta en el
pendrive, y solo entonces la mira; si acierta, lo borra. Lo mismo con el
pendrive de solo lectura: un truco gratis contra el contador sería poner la
pestaña del pendrive. Si FalOS no puede apuntar, no mira. Hasta hoy la página 0
no se escribía nunca, y el controlador USB lo hacía cumplir: lo primero que
falló fue eso.

**Lo que queda.** El contador solo para a quien prueba dentro de FalOS. Quien
copie el pendrive prueba en su ordenador sin límite, y la cuenta no va firmada.
Para eso hace falta un chip que guarde la llave y cuente él, y FalOS aún no
usa el TPM.

## Día 29: en un portátil de verdad

![FalOS en un ThinkPad L450, arrancado desde un pendrive, dice que es el mismo FalOS que la última vez](capturas/dia-29.png)

**Lo que hay.** Hasta ayer, guardar en el pendrive solo se había probado en
QEMU. Hoy en un ThinkPad L450 de 2015 con un pendrive Verbatim. El controlador
USB 3 de Intel, con su programa sin permisos y el IOMMU vigilándolo; el
pendrive, reconocido; la contraseña con `cerrojo`, escrita en él; y al volver
a arrancar, la contraseña lo abre y FalOS dice que es el mismo que la última
vez. La tarjeta de red Intel también se ve, aunque sin cable no se ha probado.

**Lo que falló.** Dos cosas. `reinicia` congelaba la pantalla: solo probaba el
reinicio de toda la vida, por el controlador del teclado, y el L450 no le hace
caso. Ahora, si no ha funcionado, prueba el registro de reinicio de los
chipsets de Intel. Y la huella del pendrive no era la de `huella.txt`.

**Lo que se aprende.** Comparé el pendrive con la ISO byte a byte: 7 sectores
distintos, todos en la tabla de particiones. Entre grabarlo y abrirlo, alguien
la había reescrito. La misma lista de particiones, pero en el sector 2 en vez
del 20, con la copia de seguridad al final de los 232 GB y sin la tabla de
Apple. Nada malo, pero la huella contaba bytes, y le habría dado una falsa
alarma a cualquiera que grabe el pendrive en Windows. Ahora la tabla cuenta por
lo que dice: qué particiones hay y dónde empiezan y acaban. Si alguien mueve
una, cambia; si la rompe, también. `comprueba.py`, de paso, ya abre pendrives
en Windows.

**Lo que queda.** No sé quién la reescribió: Windows, Rufus o el firmware del
portátil. Un teclado USB de verdad sigue sin probarse, porque el del L450 no lo
es, y la red tampoco. Y es un solo portátil.

## Día 28: que nadie cambie tu FalOS

![FalOS avisa en rojo de que el FalOS del pendrive ha cambiado desde la última vez que lo abriste](capturas/dia-28.png)

**Lo que hay.** Lo que guardas en el pendrive va cifrado, pero el FalOS que
arranca de él no. Quien lo tenga un rato podría cambiarlo por uno que se apunte
tu contraseña y devolvértelo. Hoy FalOS se mira a sí mismo: la primera vez que
pones contraseña apunta la huella del pendrive, BLAKE2b de todo menos lo
guardado, y la firma con tu llave. Cada vez que lo abres la vuelve a calcular.
Si alguien ha cambiado un solo byte de GRUB, del núcleo o de un programa, te lo
dice en rojo, y te lo seguirá diciendo hasta que escribas `pendrive sella`.

**Desde fuera.** Que un sistema diga que no lo han tocado vale lo que vale: si
lo han tocado bien, también habrán tocado eso. Por eso hay un segundo camino que
no depende de él. `usb/comprueba.py` calcula la misma huella desde otro
ordenador, y cada release trae la suya en `huella.txt`. La prueba mira que las
dos den lo mismo, byte a byte.

**Lo que se aprende.** Lo difícil no era la cuenta, era decidir qué se cuenta. Si
la huella cubre lo que guardas, cambia cada vez que guardas algo y el aviso sale
siempre, y un aviso que sale siempre no lo lee nadie. Si cubre solo el núcleo,
quien cambie GRUB pasa sin que se note. Al final es todo el pendrive hasta donde
acaba el último trozo con algo dentro, el sistema de archivos o la partición de
UEFI, saltándose solo el archivo de lo guardado, que ya va firmado aparte.

**Lo que queda.** Esto pilla un cambio torpe y a quien no sepa que existe, no a
quien sepa lo que hace. Lo de verdad sería que el TPM del ordenador midiera el
arranque antes de que corra nada del pendrive. Y sigue sin probarse en un
pendrive de verdad.

## Día 27: programar en el pendrive

![FalOS, arrancado desde un pendrive, pregunta si fal puede guardar lo que acabas de programar en él, cifrado](capturas/dia-27.png)

**Lo que hay.** Ayer, lo que programabas dentro de FalOS se quedaba en el disco.
Pero si arrancabas desde un pendrive se borraba al apagar: lo que FalOS guarda en
él medía 16 KB, y un programa ya ocupa más. Hoy ese sitio crece hasta casi un
mega, con 8 huecos para lo que haces con `fal`. Con contraseña puesta, al
compilar FalOS te pregunta, y con `deja 1` el programa y su código van al
pendrive, cifrados y firmados con tu llave. La próxima vez que arranques desde
él, al escribir la contraseña vuelven solos.

**Sin contraseña, nada.** Como con todo lo del pendrive, sin contraseña FalOS no
escribe en él ni un byte. Lo que compilas vive en la memoria, y FalOS te avisa de
que se borrará al apagar y de cómo evitarlo: `cerrojo`. Si alguien cambia un solo
bit, no lo carga. En modo invitado no está. `olvida` lo borra y deja ceros, y
`pendrive borra` ahora también vacía los programas.

**Lo que se aprende.** `pendrive borra` llenaba de ceros las dos copias y ya está.
Con los programas al lado eso no basta. Después de borrar y reiniciar, la
siguiente contraseña trae una llave nueva, y los programas viejos, firmados con
la otra, saldrían en rojo como si alguien hubiera tocado el pendrive. Una falsa
alarma es casi peor que ninguna, porque enseña a no hacer caso. Ahora borrar es
borrarlo todo. Y la prueba que lo abre desde fuera falló la primera vez por algo
tonto: `fal` guarda el código en CP437, donde la ñ es un solo byte, y yo lo leía
como UTF-8.

**Lo que queda.** Desde fuera se ve cuántos programas hay y más o menos cuánto
miden, aunque no qué son: las copias de siempre miden siempre lo mismo, estos no.
Una copia vieja entera del pendrive sigue sin notarse. Y sigue sin probarse en un
pendrive de verdad, solo en el de QEMU.

## Día 26: lo que programas se queda

![FalOS pregunta si fal puede guardar lo que acabas de programar, cifrado en el disco](capturas/dia-26.png)

**Lo que hay.** Ayer, lo que programabas dentro de FalOS se borraba al apagar, y
el código también. Hoy se queda. Al compilar, FalOS te pregunta si `fal` puede
guardarlo, y con `deja 1` el programa y su código van al disco, cifrados y
firmados. Al reiniciar vuelven solos, con el nombre de quien los hizo. Y en
`fal`, con nada escrito, Fin te dice cuáles tienes y abre el código del que
elijas, listo para cambiarlo y volver a compilar.

**Por qué pregunta.** Un programa que sigue ahí después de reiniciar es
justo lo que quiere un virus: ese es el primer sitio que se mira cuando algo raro
pasa en un ordenador. En FalOS ningún programa se queda por su cuenta.
`falsario` fabrica uno a mano y pide que se guarde, y si dices `niega`, se borra
al apagar. Si alguien cambia un solo byte de lo guardado, FalOS lo nota al
arrancar, lo dice en rojo y no lo carga. En modo invitado tus programas no están.
Y `olvida adivina` lo borra de la memoria y del disco, y donde estaba deja ceros.

**Lo que se aprende.** ChaCha20 empieza a contar desde 1 cada vez que lo
llamas. Un programa no cabe en una sola escritura del disco, así que va en
trozos, y si todos llevaran el mismo número, el primero y el segundo se cifrarían
con los mismos bytes: juntándolos se va el cifrado. Cada trozo lleva su propio
número, y una firma que lo ata a su sitio y a ese guardado, para que no se
puedan mezclar trozos de dos guardados distintos.

**Lo que queda.** Desde un pendrive, lo que programas se sigue borrando al
apagar: lo del pendrive mide 16 KB, y un programa ya ocupa más de uno. Si
alguien guarda una copia del disco y la pone otro día, vuelve lo de ese día,
entero y bien firmado. Y si se apaga a mitad de guardar, ese programa se pierde:
FalOS lo dice, pero no lo recupera.

## Día 25: programar dentro de FalOS

![fal compila un programa dentro de FalOS, y corre en su propia ventana](capturas/dia-25.png)

**Lo que hay.** Hasta hoy, los programas de FalOS se escribían fuera, en otro
ordenador, y se metían en el disco. Ahora hay uno que se llama `fal`: un editor y
un compilador de Fal juntos, escritos en Fal, que corren dentro de FalOS como un
programa más, sin permisos. Escribes, pulsas Fin, le pones nombre, y en la
consola `lanza hola` lo arranca en su propia ventana.

No hay nada debajo. Ni ensamblador ni enlazador: `fal` pasa cada línea a los
bytes que entiende el procesador. Sumar es `48 01 C8`. Saltar si no es verdad es
`0F 84` y cuatro bytes que dicen cuánto. Y como una función puede llamar a otra
que aún no ha visto, compila varias veces, hasta que todo cae en el mismo sitio
dos veces seguidas.

Entiende un trozo de Fal: enteros de 64 bits, verdadero y falso, `si`, `mientras`,
`repite`, `para cada`, funciones con recursión, `escribe`, `numero de pregunta` y
`azar entre`. Cuando algo falla al compilar, te dice la línea y te lleva a ella.
Cuando falla al correr, como dividir entre cero o una cuenta que no cabe, el
programa se para y dice en qué línea, como el Fal de siempre. La prueba
automática teclea un programa con funciones, bucles y recursión, y comprueba que
dentro de FalOS saca exactamente lo mismo que el `fal` de fuera.

**El compilador no es la puerta.** Lo fácil sería fiarse de `fal`: si lo ha
compilado él, será bueno. Pero cualquier programa puede pedirle a FalOS que
estrene uno, y `falsario` lo hace: se salta a `fal` y fabrica uno a mano, byte a
byte, que intenta guardar en el disco. FalOS lo carga igual de encerrado que
todo lo demás. Lo hecho dentro no puede guardar ni leer archivos, no puede
llamarse como un programa del disco y no puede pisar el de otro. `falsario`
prueba ocho trampas, y se le niegan las ocho.

**Lo que se aprende.** Un error de 4 bytes. El primer programa escribía "hola
desde de" en vez de "hola desde dentro": al medir cada texto descontaba 10 bytes
por las instrucciones que van detrás, y eran 6. Con un texto corto
salía un largo negativo, que para el procesador es un número enorme, y se ponía
a escribir su propio código como si fueran letras.

**Lo que queda.** Lo que haces vive en la memoria y se borra al apagar, y el
código que escribes también. Sin decimales, sin textos
en variables, sin listas. Y el editor es sencillo: ni copiar, ni deshacer.

## Día 24: la tarjeta de red de los portátiles, encerrada

![FalOS se inventa una dirección, la red le da otra, y contesta el ping](capturas/dia-24.png)

**Lo que hay.** Hasta ayer FalOS solo sabía usar una tarjeta de red de 1988 que ya
solo existe en QEMU. Ahora sabe usar la Intel de los portátiles de 2013 a 2015, la
I217 y la I218, y la 82574. Su controlador es un programa sin permisos que ve 4
páginas de registros y 21 de memoria, y nada más.

Pero esta tarjeta no es como la otra: lee y escribe la memoria por su cuenta, sin
pasar por el procesador. Encerrar al programa no sirve de nada si puede mandar al
aparato. Por eso el IOMMU vigila la tarjeta: solo alcanza esas 21 páginas, y ni
siquiera igual. Donde deja lo que llega, no puede leer. De donde coge lo que sale,
no puede escribir. Sin IOMMU, FalOS no la enciende.

`rompe red` lo enseña. El controlador le pide a la tarjeta que mande por el cable
el principio del núcleo. El IOMMU la para, FalOS cierra el controlador, lanza otro
y sigue. En la captura del cable hay 1.024 ceros donde debería estar el núcleo.

![El controlador manda leer el núcleo a la tarjeta y el IOMMU lo para](capturas/dia-24-rompe.png)

**Con qué cara se presenta.** Cada tarjeta lleva una dirección de fábrica que no
cambia nunca, y cualquier red a la que te conectas puede reconocerte por ella.
FalOS no la usa. Se inventa una en cada arranque, y otra si mueves el cable, porque
puede ser otra red.

Y en una red de verdad hay que pedir dirección. Lo normal es que un ordenador la
pida en cuanto enchufas el cable, y que de paso diga cómo se llama y qué sistema
lleva. FalOS no manda nada hasta que tú haces `ping` o dejas a un programa
conectarse, y cuando la pide dice lo mínimo, siguiendo el
[RFC 7844](https://www.rfc-editor.org/rfc/rfc7844): ni nombre, ni marca, ni qué
sistema es.

**Una red que miente.** Quien contesta a esa pregunta es un desconocido. La prueba
automática hace de red mala: 22 respuestas falsas (máscaras imposibles, direcciones
que no son de nadie, la dirección de otro), 4 con las opciones cortadas a medias, 5
que mienten sobre cuánto miden y 8 tramas rotas. FalOS no se cree ninguna, y no se
cae. Después le ofrece una dirección y le confirma otra, y tampoco.

Los programas ya no necesitan saber en qué red estás. Antes `busca` llevaba escrita
la dirección del DNS de QEMU. Ahora pide "el DNS de esta red", FalOS te pregunta, y
el programa no llega a saber cuál es.

**Lo que se aprende.** Una tarjeta de red moderna es un anillo. Son 32 fichas en
círculo, y cada una dice "aquí hay un hueco". La tarjeta las va rellenando, tú las
vas vaciando, y los dos dais vueltas sin hablaros. Todo lo demás son permisos.

Otra: antes de dejarla tocar la memoria hay que callarla. El arranque del ordenador
puede haberla usado y haberla dejado recibiendo en memoria que ya es de otro. FalOS
la reinicia primero y solo entonces le deja pasar.

Y hoy descubrí que mis programas hablaban siempre desde el mismo puerto, el 50000 y
pico. Cualquiera podía colar una respuesta falsa sin ver la pregunta. Ahora sale al
azar cada vez.

**Lo que queda.** Prometí un ordenador de verdad, y solo lo he probado en QEMU: la
I218 del L450 todavía no la he visto moverse. Si tu portátil lleva otra, sigue sin
red. No hay wifi. Y la red sabe lo que tú le pides: quien manda en ella puede
mandarte al DNS que quiera.

## Día 23: guardar en el pendrive, cifrado, como prometí

![Después de reiniciar y escribir la contraseña: FalOS ha abierto el pendrive y se acuerda](capturas/dia-23.png)

**Lo que hay.** Hasta ayer, FalOS desde el pendrive se olvidaba de todo al apagar.
Prometí que lo que escribas seguiría ahí, y que quien se lleve el pendrive no
leería nada sin tu contraseña. Aquí está.

Sin contraseña no escribe ni un byte, como siempre. Con `cerrojo`, lo que guardan
tus programas y los permisos que das para siempre van al pendrive. Apagas,
vuelves otro día, escribes la contraseña y está todo.

**Lo que ve quien se lo lleva.** Que hay algo guardado y cuántas veces se ha
escrito. No ve qué, ni cuánto ocupa, ni los nombres de los archivos: se escribe
siempre el mismo trozo entero, 16 KB de ruido, guardes una nota o veinte. La llave
está dentro, pero envuelta con tu contraseña, y probar una contraseña cuesta
llenar 19 MB de memoria dos veces. Es lo que recomienda OWASP, y casi diez veces
la memoria que usaba FalOS hasta hoy.

La prueba automática hace de ladrón: busca los nombres y la contraseña en la
imagen, y no están. Y hace también de dueño desde fuera: la abre con un Python que
no usa nada de FalOS y con la biblioteca de referencia de Argon2, para que se vea
que el cifrado es el que digo y no uno que solo entiendo yo. Byte a byte está en
[PENDRIVE.md](PENDRIVE.md), y abrirlo es ya el punto 8 del [reto](RETO.md).

**Quitarlo a medias.** Un pendrive se quita cuando a uno le da la gana. Por eso hay
dos copias, y la nueva se escribe siempre encima de la vieja. Si se corta, la firma
no cuadra y queda la otra. Si alguien cambia un bit, lo mismo, y FalOS lo dice. Y
si no cuadra ninguna, no escribe encima: a lo mejor se puede salvar.

![Con un bit cambiado en la última copia, FalOS abre la anterior y lo avisa](capturas/dia-23-tocado.png)

Solo usa el pendrive del que arrancó, y lo comprueba cada vez que lo enchufas. Si
le pones otro, no lo toca. Si le pones una copia vieja del tuyo, tampoco.

**Lo que se aprende.** Un pendrive habla SCSI, el idioma de los discos de 1986.
Cada orden va en un sobre de 31 bytes que empieza por `USBC`, y la respuesta, en
uno de 13 que empieza por `USBS`. Lo demás es leer y escribir sectores.

Y un pendrive dice "hecho" antes de hacerlo. Se guarda lo que le mandas y lo
escribe cuando puede. Hay una orden para que lo asiente de verdad, y hay que
mandarla dos veces y en orden: primero lo cifrado, después la cabecera que dice
que vale. Al revés, un corte de luz deja una cabecera buena con lo de dentro a
medias.

También que no hace falta una partición. El sitio donde se guarda es un archivo
más de la imagen, lleno de ceros, y FalOS lo busca por su nombre. La imagen se
graba igual que antes.

**Lo que queda.** Solo lo he probado en QEMU, por USB 2 y por USB 3, y en ningún
pendrive de verdad. Necesita IOMMU y un puerto sin hub, y caben 28 archivos de 512
bytes.

Y esto protege de quien se lo lleva, no de quien te lo devuelve: alguien con el
pendrive en la mano puede cambiar el propio FalOS por uno que se apunte tu
contraseña. Tampoco se nota si te cambia todo el contenido por el de hace un mes.
Y si cambias la contraseña porque alguien la sabe, la memoria del pendrive puede
guardar por dentro una copia que se abre con la vieja. Está todo contado en el
[README](README.md#lo-que-no-cubre).

## Día 22: un teclado USB, como prometí

![Un teclado recién enchufado: arriba, en amarillo, FalOS dice qué código hay que teclear en él](capturas/dia-22.png)

**Lo que hay.** Ayer prometí el teclado USB, el primer aparato de verdad que pasa
por el IOMMU. Aquí está, y FalOS ya se puede usar en un ordenador sin PS/2, si
tiene IOMMU.

El controlador USB (xHCI) es el primer aparato de FalOS con DMA. Lo lleva un
programa del anillo 3, como los demás, que solo tiene los registros del aparato
y 64 páginas de memoria. Y el aparato ve esas mismas 64 páginas y ninguna más:
el IOMMU se encarga. Hacen falta las dos cosas. Un controlador encerrado en una
caja no sirve de nada si puede pedirle al aparato que lea la memoria por él.

`rompe usb` hace justo eso: le pide al controlador que mande al aparato leer en
`0x100000`, donde empieza FalOS. El IOMMU lo para y lo apunta, y FalOS cierra el
controlador y lanza otro. Todo lo demás sigue.

![rompe usb: el controlador mandó al aparato leer la memoria del núcleo, el IOMMU no le dejó y FalOS lanza otro](capturas/dia-22-rompe.png)

Sin IOMMU, o si el IOMMU dice que no vigila ese aparato, FalOS no enciende el
USB, y explica por qué. Podría encenderlo sin más, como hace casi todo el mundo,
pero entonces la caja sería de mentira.

**Un teclado que no es un teclado.** Un pendrive trucado puede decir que es un
teclado y escribir órdenes más rápido que tú. Se llama
[BadUSB](https://srlabs.de/blog/usb-peripherals-turn), se enseñó en 2014 y se
vende hecho. El IOMMU no pinta nada ahí: el aparato no toca la memoria, solo
teclea.

Así que el teclado que ya estaba al arrancar vale, y el que se enchufa después no
escribe nada hasta que se teclea en él el código de 6 cifras que sale en la
pantalla. Tú lo lees. El aparato no ve la pantalla, y solo le queda adivinar: a
los tres fallos FalOS no le hace caso hasta que lo desenchufes, y no da otro
código en 30 segundos. Con la pantalla bloqueada también lo pide.

La prueba automática enchufa un segundo teclado con FalOS en marcha, desenchufa
el primero, escribe sin el código y mira que no llega nada. Luego lee el código
de la memoria de la máquina virtual, lo teclea, y ya llega. Después rompe y
cuelga el controlador, y falla el código tres veces.

**Lo que arreglé de ayer.** Al volver sobre el IOMMU salieron cosas que no estaban
bien contadas o no estaban bien hechas.

- Decía "ningún aparato toca la memoria" sin mirar qué aparatos vigila de verdad
  la unidad que enciende. Ahora lo mira antes de fiarse.
- `dma` decía "bloqueado" con solo ver que no se había leído nada. Ahora solo lo
  dice si el IOMMU ha apuntado el intento.
- Si el IOMMU no contestaba a un aviso, seguía adelante. Ahora no lo da por
  encendido.
- Un aparato podía fingir una interrupción escribiendo donde van. Ahora FalOS
  enciende la otra mitad de VT-d, el remapeo de interrupciones, con la tabla
  vacía: ningún aparato vigilado puede mandar ninguna. FalOS no las necesita, porque el
  reloj y el PS/2 llegan por otro camino y al USB le pregunta 100 veces por
  segundo.
- Por UEFI no encontraba las tablas ACPI. Ahora las busca también en los trozos
  que el mapa de memoria marca como suyos, y la prueba automática lo arranca por
  UEFI con IOMMU y teclado USB.

**Lo que se aprende.** Un controlador USB se maneja con anillos: listas de órdenes
en memoria que él va leyendo por DMA, y otra donde él escribe lo que ha pasado.
Para saber qué entradas son nuevas, cada una lleva un bit que cambia de valor en
cada vuelta. No hay que borrar nada ni contar nada: si el bit es el de esta
vuelta, es nueva.

Y un teclado USB no avisa de qué tecla has pulsado. Manda las seis que tienes
pulsadas ahora mismo. Lo de "pulsada" y "soltada" lo deduce el controlador
comparando con la vez anterior, y repetir la letra mientras la aguantas también
es cosa suya. El PS/2 lo hacía el propio teclado.

**Lo que queda.** Solo lo he probado en QEMU, con dos controladores xHCI: el suyo y
el de NEC. Solo teclados: ni ratones USB, ni pendrives, ni nada que vaya por un
hub. Las luces del teclado no se encienden. Y el código protege de un aparato,
no de alguien sentado delante, que lo lee en la pantalla igual que tú.

## Día 21: el IOMMU, como prometí

![dma con IOMMU: el aparato de prueba copia dentro de su página, y leer el núcleo o escribir en una página ajena queda bloqueado](capturas/dia-21.png)

**Lo que hay.** Ayer prometí el IOMMU para hoy. Aquí está.

Hasta ayer, todo lo que protegía la memoria lo vigilaba el procesador: las
tablas de páginas, los permisos, el anillo 3. Pero hay aparatos que escriben
en la memoria sin pasar por él. Una tarjeta de red deja ahí lo que llega, un
disco lo que lee, un controlador USB lo que tecleas. Es el DMA, y el aparato no
tiene tablas ni permisos: escribe en la dirección que le digan, o en la que
quiera si alguien lo ha trucado. Así se lee la memoria entera desde fuera, la
llave de lo cifrado incluida. [Thunderclap](https://thunderclap.io) lo
demostró en 2019 con un aparato enchufado por Thunderbolt.

El IOMMU se pone en medio, e Intel lo llama VT-d. Hace con los aparatos lo que
las tablas de páginas hacen con los programas: cada aparato tiene las suyas, y
lo que no está en ellas no existe para él. Desde hoy FalOS lo enciende al
arrancar con las tablas vacías. Ningún aparato toca nada que no se le haya
dado.

Para verlo hace falta un aparato con DMA, y FalOS aún no maneja ninguno: el
teclado, el disco y la red van por puertos. Así que `dma` usa el aparato de
prueba de QEMU (`-device edu`), que copia lo que le pidas. FalOS le da una
página suya y le pide tres cosas: copiar dentro de esa página, leer el código
del núcleo y escribir en una página ajena. Con IOMMU, la primera sale y las
otras dos no, y el IOMMU apunta qué intentó y dónde. Sin IOMMU, el aparato se
trae `02 B0 AD 1B`, los cuatro bytes con los que empieza FalOS, y escribe donde
no debe.

![dma sin IOMMU: el aparato lee el código del núcleo y escribe en una página que no es suya](capturas/dia-21-sin.png)

La prueba automática arranca las dos máquinas cada vez que subo algo. La de sin
IOMMU está para que la otra no pueda aprobar a ciegas: si el aparato no
copiara nada, las dos dirían "bloqueado".

**Lo que se aprende.** Para encontrar el IOMMU hay que leer las tablas ACPI que
deja la BIOS: una con la firma `RSD PTR ` lleva a la lista de tablas, y en ella
está DMAR, que dice dónde están los registros de cada unidad. Mi primera regla
era encender solo la unidad marcada "para todos los aparatos", y el QEMU 11 con
el que pruebo no marca la suya así: FalOS decía que no había IOMMU teniendo uno
delante. Ahora
enciende la primera que no sea la de la gráfica integrada, que en un portátil
lee la pantalla de la memoria por su cuenta.

Otra: muchos IOMMU de Intel de la época del L450 no miran la caché del
procesador cuando leen sus tablas. Lo que FalOS acaba de escribir puede estar
aún en la caché, y el IOMMU leería lo de antes. Fal tiene desde hoy
`vacia_caches`, que lo baja todo a la memoria, y FalOS la llama antes de cada
aviso al IOMMU.

Y una trampa de mi propio lenguaje que ya me mordió el día 5: en Fal,
`para cada k desde 1 hasta 0` cuenta hacia atrás, 1 y 0, en vez de no hacer
nada. En QEMU la BIOS no reserva ningún trozo de memoria para sus aparatos, así
que el bucle que los repasa iba de 1 a 0, y FalOS se paraba buscando el trozo
número 0. Los bucles que pueden quedarse vacíos ahora son `mientras`.

**Lo que queda.** Solo lo he probado en QEMU. El L450 arranca por UEFI, y por
ese camino GRUB no le dice a FalOS dónde están las tablas ACPI, así que allí el
IOMMU se queda apagado y `dma` lo dice. Lo que la BIOS reserva para sus
aparatos (el USB que imita un teclado PS/2, por ejemplo) FalOS se lo da sin
mirar, y ese camino tampoco se ha probado: QEMU no reserva nada. Falta el
remapeo de interrupciones, la otra mitad de VT-d, sin el que un aparato puede
fingir una interrupción. Y hoy ningún aparato de verdad pasa por el IOMMU: el
primero será el teclado USB.

## Día 20: Meltdown, como prometí

![tablas 10: la consola ve 7 páginas del núcleo, cuando antes eran 196.607, y espia ya no lo encuentra en sus tablas](capturas/dia-20.png)

**Lo que hay.** Ayer prometí Meltdown para hoy. Aquí está.

Hasta ayer, cada programa llevaba en sus tablas de memoria el núcleo entero:
196.607 páginas, marcadas como prohibidas. El procesador no le dejaba leerlas,
y `espia` lo comprobaba cada día: lee la memoria del núcleo y FalOS lo cierra.
Pero muchos Intel de antes de 2019, como el del ThinkPad L450 donde arranca
FalOS, leen por adelantado, antes de mirar el permiso, y lo leído deja huella
en la caché. Midiendo tiempos, un programa puede sacar byte a byte lo que no le
dejan leer. Eso es [Meltdown](https://meltdownattack.com), y lo prohibido
incluía la llave que cifra lo que guardas, el portapapeles y las teclas que van
a otros programas.

El arreglo es que no esté. Ahora cada programa tiene en sus tablas su memoria y
siete páginas del núcleo: el código de la puerta por donde se entra, las tablas
que el procesador lee para encontrarla y la pila de entrada del propio
programa. Al entrar, lo primero que hace FalOS es pasar a sus tablas, y lo
último antes de volver, poner las del programa. Linux hizo lo mismo en 2018 y
lo llama KPTI.

`tablas N` lo cuenta: la consola ve 7 páginas del núcleo, cuando antes eran
196.607. Y `espia` ya no choca con un permiso: la dirección que lee no existe
para él. La prueba automática comprueba las dos cosas cada vez que se sube algo,
y Fal tiene una suya que monta dos juegos de tablas y mira lo mismo.

**Lo que cuesta.** Cada cambio de tablas tira lo que el procesador tenía
traducido, y hay dos por llamada. Lo he medido con un programa nuevo, `mide`,
que cuenta cuántas veces puede llamar a FalOS en un segundo. En una máquina
virtual con aceleración, ayer eran 5,1 millones, y hoy, 2,3: cada llamada pasa
de 0,2 a 0,44 µs. En QEMU sin aceleración, que es lo que usa la prueba
automática, es peor: de 1,1 millones a 0,14, porque QEMU tira toda su caché en
cada cambio. Para lo que hace FalOS no se nota, pero el precio está ahí.

![mide: 2,3 millones de llamadas por segundo; ayer eran 5,1](capturas/dia-20-mide.png)

**Lo que se aprende.** Lo delicado es el instante del cambio. Justo después de
cargar las tablas nuevas, el procesador sigue ejecutando la instrucción
siguiente, y la pila sigue donde estaba. Así que todo lo que se toca en ese
instante tiene que estar en los dos juegos de tablas y en la misma dirección:
el código que corre, la pila con los registros del programa y lo que lee el
procesador para entrar. Si falta una sola página, el fallo llega cuando el
procesador ya no puede avisar de nada, y el ordenador se reinicia en silencio.
Por eso el compilador de Fal ahora junta todo eso en sus propias páginas,
aparte del resto del núcleo, y FalOS solo pone esas.

Y otra: para cerrar Meltdown no hace falta reproducirlo. En QEMU sin KVM no
sale, y no he lanzado el ataque en el portátil. Lo que se comprueba es que no
hay nada que leer, y eso se cuenta.

**Más cosas.** La prueba automática falló ayer y hoy en GitHub, una vez cada
día y en sitios distintos del disco, y en mi ordenador nunca. Ayer dejó la
pista: "el disco no me deja escribir". Después de escribir, el controlador del
disco le pide que vacíe su caché y espera a que acabe, pero contaba 200.000
vueltas en vez de tiempo. En una máquina lenta, el disco tardaba más que esas
vueltas y el controlador daba la escritura por fallida. Ahora espera hasta 5
segundos, cediendo su turno mientras tanto. Y si `olvida` falla, ya no lo dice
solo en la pantalla: también queda en lo que lee la prueba, para que la próxima
vez se vea por qué.

**Lo que queda.** Linux abarata el coste marcando cada juego de tablas con un
número, PCID, para que el procesador no lo tire al cambiar. FalOS aún no, y lo
paga también un procesador que no lo necesita. Y Spectre es otra cosa: engaña
a la predicción de saltos para que el propio núcleo lea por adelantado lo que
no debería, y pide otros arreglos.

## Día 19, por la tarde: la consola sale del núcleo, como prometí

![rompe consola: la consola intenta apagar el ordenador, el procesador la para y FalOS lanza otra](capturas/dia-19-consola.png)

**Lo que hay.** Ayer prometí sacar hoy la consola del núcleo. Por la mañana lo
había pasado al día 20, porque arreglar iba primero, pero lo prometido era para
hoy. Aquí está.

La consola es lo que lees y escribes: la línea con su cursor, el historial con
las flechas, entender qué orden has escrito, la ayuda y el reto. Hasta hoy todo
eso corría dentro del núcleo, con todos los permisos. Ahora es
[consola.fal](consola.fal), un programa en el anillo 3, en su caja, como el
teclado o el disco: no toca puertos, ni el disco, ni la red, ni la memoria de
nadie. FalOS la lanza desde su propia imagen y no desde el disco, así que nadie
la puede cambiar por otra tocando el disco.

Para hacer algo, la consola le pide la orden al núcleo con una llamada nueva, la
18, que solo tiene ella. El núcleo mira quién llama, y a cualquier otro programa
se la niega y la cuenta como rechazada. `mandon` lo intenta: finge ser la
consola y pide `deja siempre`, `invitado` y `reinicia`. Las tres, rechazadas.

Y si se rompe, FalOS sigue. `rompe consola` hace que intente apagar el ordenador
por el puerto 100: el procesador la para, y en 10 ms hay otra esperando. Pierde
el historial, que vivía en ella, y nada más. `cuelga consola` la deja dando
vueltas sin contestar, y el vigilante la cambia al segundo. Una prueba automática
hace las dos cosas, y también `para 10`, cada vez que se sube algo.

Y lo he probado en el ThinkPad L450, con la imagen que hizo GitHub. Por BIOS,
como el día 17, y por primera vez por UEFI, sin Secure Boot: arranca igual por
los dos caminos. En el portátil la consola rota vuelve en menos de 10 ms, y la
colgada la cambia el vigilante al segundo, como en QEMU.

**Lo que se aprende.** Mover el código fue lo fácil. Lo difícil fue el orden de
las teclas. Escribes `cerrojo`, Intro y tu contraseña nueva muy deprisa. La
consola tarda un poco en pedirle la orden al núcleo, y en ese rato las teclas de
la contraseña ya le han llegado a ella, que es un programa. Antes daba igual,
porque todo era el núcleo. Ahora, mientras hay una orden a medias, lo que
escribes se queda en el núcleo, y lo que ya le había llegado a la consola vuelve
atrás, en el mismo orden. Si la orden pide contraseña, se la queda el núcleo y
la consola no la ve nunca. Si no, se lo devuelve.

**Lo que queda.** Lo que hacen las órdenes sigue dentro: lanzar un programa o
enseñarte las tareas y el registro lo hace el núcleo, y la consola solo le dice
cuál. Por eso el núcleo apenas adelgaza, de 6.499 líneas a 6.434: lo que antes
leía él del teclado ahora se lo manda un programa, y tiene que comprobarlo todo
otra vez. Y la consola puede decir `deja` por ti, porque es lo que tiene que
poder hacer. Lo que la separa de los demás es que solo ella tiene esa llamada,
y que solo le llega lo que tecleas tú.

## Día 19: lo rompí yo antes que nadie, y lo arreglé

![trampa: su pregunta falsa dentro de la ventana, y la de verdad, ya contestada, fuera](capturas/dia-19.png)

**Lo que hay.** Ayer abrí el reto. Antes de que nadie lo intentara, me puse a
mirar FalOS como lo miraría quien quiere romperlo, y encontré cuatro fallos de
los que cuentan. Hoy están arreglados, y cada uno tiene una prueba que lo
intenta cada vez que se sube algo:

- **Una sola llamada tiraba FalOS entero.** Guardar, leer o conectar desde una
  posición enorme de la mesa hacía que el núcleo sumara dos números que no caben
  en 64 bits. Fal no deja que un número dé la vuelta, a propósito, porque eso
  es un agujero: para el núcleo. Pero aquí lo que se paraba era todo. Ahora se
  compara restando, y `tumba` lo intenta.
- **Una ventana podía mentir.** Un programa ponía su ventana encima de la
  pregunta de permiso de la consola y pintaba dentro otra: que `busca` quería
  hablar con el DNS, cuando el que pedía era él, y a otro sitio. Ahora, mientras
  FalOS pregunta, las ventanas se esconden y el teclado vuelve a la consola.
  `trampa` lo intenta: su pregunta falsa solo se ve cuando ya has contestado a
  la de verdad.
- **Sin RDRAND, la llave salía de la hora.** En un procesador sin generador de
  azar, o en QEMU sin `-cpu max`, la llave que cifra lo que guardan los
  programas salía del reloj. Con un disco copiado y la hora del archivo, un
  guion de Python la sacaba en 3 segundos, también con contraseña. Ahora FalOS
  lee el contador del reloj del ordenador, que va a 1,19 MHz, en cada tecla y
  cada movimiento del ratón, y encadena esas medidas con BLAKE2b. El mismo guion
  ya no encuentra nada, y la prueba automática lo comprueba.
- **Dos archivos con el mismo nombre.** Un disco con un `serpiente.prg` de más
  arrancaba el falso, y el falso heredaba la clave y el permiso para siempre del
  de verdad. Ahora `haz_disco` no deja hacerlo, y si alguien escribe el disco a
  mano, FalOS no abre ninguno de los dos.

![tumba: las tres llamadas que ayer tumbaban FalOS, rechazadas](capturas/dia-19-tumba.png)

**Lo que se aprende.** Repasando las pruebas encontré otro fallo, este en las
pruebas mismas. Cuando el núcleo se para, Fal escribe "X" al principio de la
línea, y las pruebas buscaban "  X  ", con dos espacios delante: así lo escribía
Fal cuando escribí la prueba, el día 1, y cambió esa misma mañana. Desde
entonces, 18 días, esa comprobación no miraba nada. Si algo hubiera parado FalOS
en mitad de una prueba, solo lo habría pillado otra comprobación, por suerte.
Ahora busca bien, y no había nada escondido. Una prueba que nunca falla también
puede ser una que no mira.

**Más cosas.** Si el ordenador no tiene teclado PS/2, FalOS lo dice en rojo al
arrancar, en vez de quedarse sin hacer caso. Sin RDRAND, la portada lo avisa. El
invitado ya no puede leer `cerrojo.sis`. El programa de la pantalla ya no ve la
memoria de al lado si la pantalla no empieza en un borde de 2 MB. Y el README
tiene una tabla de los ordenadores donde ha arrancado, con una
[plantilla](https://github.com/NissanBoss/FalOS/issues/new?template=arranca.yml)
para que añadas el tuyo.

**Lo que queda.** Hay uno que no se arregla en un día: Meltdown. Cada programa
lleva en sus tablas de memoria la del núcleo entera, marcada como prohibida, y
en un Intel de antes de 2019, como el del portátil donde arrancó FalOS, eso se
puede leer por especulación. El arreglo es separar las tablas del núcleo de las
de los programas, como hizo Linux en 2018. Tendrá su día, y mientras tanto está
contado en el README.

## Día 18: la imagen para que lo arranques tú, y un reto para romperlo

![reto: las siete cosas que tendría que conseguir un programa para ganarme](capturas/dia-18.png)

**Lo que hay.** Desde hoy, FalOS se descarga. En
[Releases](https://github.com/NissanBoss/FalOS/releases/latest) están la imagen
para un pendrive, el núcleo y el disco para QEMU, y el compilador de Fal con el
que se hizo, para Linux, Windows y Mac. No hace falta instalar Go ni GRUB.

Y un reto. La orden `reto` dice lo que tendría que conseguir un programa para
ganarme: leer lo que guarda otro, salir a la red o guardar sin permiso, leer el
portapapeles, salirse de su caja y seguir vivo, tirarme entero o saltarse el
cerrojo. Y vale igual que FalOS te mienta: que la pregunta de permiso diga otro
programa u otro sitio de lo que de verdad pasa. Las reglas, las llamadas al
sistema que tiene un programa y cómo avisar están en [RETO.md](RETO.md).

```
reto
```

**La imagen no sale de mi ordenador.** La hace GitHub desde el commit de la
etiqueta, y solo la publica si antes pasan todas las pruebas, también las que
arrancan el pendrive por BIOS y por UEFI. Con ella van sus sumas SHA-256 y el
commit de Fal con el que se compiló, para que se sepa de dónde sale cada byte.

**La seguridad.** Hasta hoy, quien intentaba romper FalOS era yo, con los
programas que lo intentan: `espia`, `ladron`, `chivato`, `cambiazo` y los demás.
Yo sé dónde mirar, y por eso mismo no se me ocurre mirar en otros sitios. El
README lo dice desde el primer día: un sistema es seguro cuando alguien de fuera
intenta romperlo y no puede, y eso aquí aún no ha pasado. A partir de hoy puede
pasar.

**Lo que se aprende.** Para el reto había que escribir todo lo que un programa
puede pedirle al núcleo, y cabe en una tabla de 18 filas. Eso es toda la
superficie: un ataque tiene que pasar por una de esas 18 llamadas, por la mesa
que comparte con el núcleo o por la cabecera del programa, que FalOS lee antes
de cargarlo. Verlo escrito en una tabla ayuda a saber dónde buscar.

**Lo que costó.** Antes de invitar a nadie repasé lo del día 17, y había un
agujero. Si GRUB cargaba el disco por encima de los 64 MB, FalOS lo usaba igual
pero no lo apartaba, y podía darle esa memoria a un programa. En el portátil y
en QEMU lo carga abajo, por eso no se vio. Ahora solo acepta el disco si cae
donde lo protege.

## Día 17: FalOS sale de QEMU y arranca en un portátil de verdad

![FalOS en un ThinkPad L450, arrancado desde un pendrive](capturas/dia-17.jpg)

**Lo que hay.** Hasta hoy FalOS solo había arrancado en QEMU, un ordenador de
mentira. Hoy arranca en un ThinkPad L450 de 2015, desde un pendrive. La foto es
de la pantalla del portátil, hecha con un móvil: en un ordenador de verdad no
hay captura que valga.

El pendrive lleva GRUB, FalOS y su disco. GRUB carga los dos en la memoria y
salta a FalOS, que ya no necesita nada más del pendrive. Funciona lo mismo que
en QEMU: el teclado español, el TrackPoint, las ventanas, la serpiente, las
notas cifradas y el registro.

**No se instala.** El portátil tiene Qubes en su disco, y FalOS no lo toca. Su
disco va entero en la memoria, y el programa del disco lo lee y lo escribe
ahí, sin poder tocar ni un puerto: el núcleo ni se los abre. Lo que guardes se
borra al apagar. Quitas el pendrive y el portátil vuelve a ser el de antes.

![disco: el pendrive entero en la memoria, leído por un programa que no toca ningún puerto](capturas/dia-17-disco.jpg)

**Lo que hizo falta.** En QEMU, FalOS pintaba con una tarjeta gráfica que solo
existe en QEMU, y leía un disco IDE que un portátil de ahora no tiene. Las dos
cosas tenían que cambiar:

- **La pantalla la da GRUB.** FalOS le pide una de 1024x768, GRUB la enciende y
  le dice dónde está y cómo van los colores. El programa de la pantalla pinta
  ahí el mismo cuadro de siempre, centrado, y ya no toca ningún puerto.
- **El disco va como un módulo.** GRUB lo carga detrás de FalOS, y FalOS se
  aparta para no pisarlo: antes apuntaba qué páginas están libres justo donde
  ahora está el disco.

Para eso Fal ha cambiado su cabecera de arranque: ahora le dice a GRUB que
quiere una pantalla de píxeles. Sin eso, en un ordenador con UEFI no hay
ninguna pantalla que FalOS sepa usar.

![notas en el portátil: lo que escribes se cifra antes de guardarlo](capturas/dia-17-notas.jpg)

**La seguridad.** La prueba automática hace la imagen del pendrive y la arranca
dos veces en QEMU como si fuera un USB, sin ningún disco conectado: una por
BIOS y otra por UEFI. Guarda dos veces en el disco de la memoria, lo vuelve a
leer, y al final compara la imagen byte a byte con la de antes. Tiene que
estar igual: FalOS no ha escrito nada en el pendrive.

**Lo que se aprende.** Un ordenador de verdad no se parece a QEMU en lo que
importa. QEMU tiene una tarjeta gráfica que se maneja con dos puertos, y un
portátil tiene la de Intel, con cientos de registros y un manual de miles de
páginas. La salida
es la de siempre: que alguien que ya la conoce (aquí, la BIOS a través de
GRUB) la encienda, y pintar encima.

**Lo que costó.** GRUB no le hacía caso a su propio archivo de ajustes: le
pedía 1024x768 en `grub.cfg` y daba 800x600 a 24 bits, y una entrada para el
modo de texto daba píxeles igual. Solo obedece a la cabecera del núcleo. Y los
colores salieron cambiados, el azul verde y el verde rojo: la especificación
de multiboot dice que los colores van desde el byte 110, y GRUB los deja desde
el 112. FalOS mira los dos sitios.

`ping` en el portátil no sale: tiene una tarjeta de red de Intel, y FalOS solo
sabe usar la NE2000. Lo dice así, sin mandarte a QEMU.

## Día 16: un programa solo sale a la red si le dejas, y solo a donde le dejas

![busca pide permiso para preguntar al DNS, y con deja 1 le llegan las direcciones de fal-lang.org](capturas/dia-16.png)

**Lo que hay.** Un programa ya puede hablar con alguien de fuera, pero tiene que
pedírtelo. Hace una llamada con la dirección, el puerto y lo que quiere mandar, y
se queda esperando. FalOS te dice quién es, a dónde quiere ir, a qué puerto (y
qué suele haber en él: DNS, la hora, una web) y cuántos bytes mandaría.

```
lanza busca
deja 1
lanza chivato
niega 2
registro
```

`busca` le pregunta al DNS de QEMU dónde está fal-lang.org. Con `deja 1` sale la
pregunta, vuelve la respuesta, y te enseña las cuatro direcciones. Mientras
habla, la barra de arriba dice `busca habla con 10.0.2.3`, en el color del
programa. `chivato` quiere contarle a un servidor de fuera qué programas usas.
Con `niega 2` no sale nada, ni siquiera la pregunta ARP de la puerta de salida.

![chivato lo intenta tres veces: la segunda ni pregunta, y la tercera, con otro servidor, vuelve a preguntar](capturas/dia-16-chivato.png)

**El permiso va por dirección.** Si dejas a `busca` hablar con 10.0.2.3, solo
puede hablar con 10.0.2.3. Si quiere ir a otro sitio, te vuelve a preguntar. Si
niegas una dirección y el programa insiste con la misma, FalOS ya no te molesta:
le dice que no y lo apunta. El permiso dura hasta que el programa se cierra.

El mensaje lo arma el núcleo, no el programa: UDP con su suma de control, dentro
de IP, dentro de una trama que le pasa al controlador. El programa no elige de
dónde sale ni por qué puerto, y la respuesta solo le llega si viene de la
dirección y el puerto a los que preguntó.

**La seguridad.** La prueba automática graba todo lo que pasa por la tarjeta.
Deja a `busca` y niega dos veces a `chivato`. En la grabación tiene que haber un
solo mensaje UDP, a 10.0.2.3, puerto 53, con las sumas de control bien y la
pregunta por fal-lang.org dentro, y su respuesta. Hacia los servidores de
`chivato`, nada. Y en el registro, lo que dejaste, lo que negaste y cada vez que
un programa se quedó sin salir.

![El registro: a quién dejaste hablar, a quién no, y cuántos bytes volvieron](capturas/dia-16-registro.png)

**Lo que se aprende.** Un cortafuegos de los que preguntan, como OpenSnitch o
Little Snitch, vigila desde fuera: el programa ya tiene la red, y alguien la
intercepta. Aquí es al revés. La única forma de salir es pedirlo, así que no hay
nada que interceptar ni por dónde colarse. Y una pregunta al DNS ya cuenta
mucho: a dónde vas a ir, antes de ir.

**Lo que costó.** La línea del registro para cada intento que no sale era
demasiado larga: con ` (2 veces)` detrás se pasaba de las 80 columnas y partía
la pantalla. Quedó en `no le dejé hablar con`. Y `cambiazo`, el programa que
prueba llamadas con argumentos malos, tenía que seguir en 49 rechazadas: una
llamada a la red mal hecha cuenta como rechazo, igual que las demás.

## Día 15: la red, y nada sale sin que lo pidas

![ping a 10.0.2.2: cuatro de cuatro, y sale porque lo has pedido tú](capturas/dia-15.png)

**Lo que hay.** FalOS sabe usar una tarjeta de red, la NE2000, y la primera
orden que la usa es `ping`. Pregunta quién tiene esa dirección, le manda cuatro
ecos, uno por segundo, y dice cuántos vuelven y cuánto tardan. Mientras dura, la
barra de arriba dice a quién, y el registro lo apunta.

```
ping
ping 10.0.2.99
red
registro
```

El controlador es un programa más, en su caja, como el del disco: el procesador
solo le deja tocar los 32 puertos de la tarjeta. Elegí la NE2000 por eso. Es una
tarjeta de los noventa que mueve cada trama byte a byte por sus puertos, y no
escribe en la memoria por su cuenta. Una tarjeta moderna sí lo hace, y entonces
su controlador podría usarla para escribir donde quisiera, saltándose la caja.

ARP, IP e ICMP los arma el núcleo, y le pasa al controlador la trama hecha. La
dirección es fija, la de la red de QEMU: 10.0.2.15. Cada eco lleva dentro un
texto: `FalOS: solo sale si tu lo pides.`

**Y nada más.** FalOS no envía nada al arrancar. Ni DHCP, ni anuncios, ni una
trama. Ningún programa tiene una llamada para la red. `escucha` las prueba todas,
no encuentra ninguna, y cuando intenta tocar la tarjeta él mismo, el procesador
lo para. `red` dice cuántas tramas han salido desde que arrancaste, y si no has
hecho ping, son cero.

![escucha busca por dónde salir y el procesador lo para](capturas/dia-15-escucha.png)

**La seguridad.** La prueba automática le pone a QEMU un filtro que graba todo lo
que pasa por la tarjeta. Primero arranca, lanza `escucha` y `fisgon`, enciende
la tarjeta con `red`, cuelga el controlador y lo rompe: de FalOS no ha salido ni
una trama. Luego hace ping, y abre la grabación en Python: una pregunta ARP,
cuatro ecos con las sumas de control bien, numerados del 1 al 4 y con su texto, y
cuatro respuestas. Con una dirección que no existe, tres preguntas ARP y nada
más. Y sin tarjeta, `ping` te dice cómo arrancar QEMU con ella.

![El registro: a quién hiciste ping y cuántos contestaron](capturas/dia-15-registro.png)

**Lo que se aprende.** Lo difícil de la red no es enviar, es callarse. Un sistema
normal habla nada más encenderse: pide una dirección, se anuncia, busca
actualizaciones, pregunta la hora. Aquí lo que sale es lo que pides tú, y la
prueba lo graba para que no dependa de creérselo.

**Lo que costó.** La dirección de la tarjeta salía `1a:1a:1a:1a:1a:1a` y nada se
enviaba. En Fal, `lee_puerto de base mas registro` se lee como
`(lee_puerto de base) mas registro`: leía siempre el mismo puerto y le sumaba el
número. Con paréntesis, salió la de verdad. Y medir el tiempo: la consola espera
a la respuesta durmiendo, y no había nada que la despertara a cada tic del reloj.
Ahora el reloj la despierta, y por eso el tiempo va de 10 en 10 ms.

## Día 14: lo que guardan los programas va cifrado, y el invitado no deja rastro

![Modo invitado: veces guarda, pero solo en memoria, y el disco no se toca](capturas/dia-14.png)

**Lo que hay.** Todo lo que guarda un programa va cifrado, cada uno con su
clave, sin que el programa lo pida ni lo pueda evitar. Y un modo invitado:
`invitado`, o Intro sin escribir nada en la pantalla de bloqueo, y desde ese
momento no se escribe nada en el disco.

```
lanza veces
deja 1
lee veces.dat
invitado
```

FalOS tiene una llave de 32 bytes, sacada del azar del procesador. De ella sale
la clave de cada programa: BLAKE2b con la llave, de "guardado:" y su nombre. Son
64 bytes: 32 para cifrar con ChaCha20 y 32 para firmar. Cada guardado lleva
delante "FAL1" y un número que no se repite, y detrás la firma: 48 bytes más.
Por eso un programa ahora guarda hasta 464 bytes y no 512.

Al leer, si la firma no cuadra, el programa no recibe nada y el registro lo
apunta en rojo. Si el archivo ni siquiera va cifrado, tampoco se lo da: no hay
forma de que esté ahí sin que alguien lo haya puesto a mano.

![El registro: veces pidió su archivo, estaba tocado y no se lo di](capturas/dia-14-registro.png)

**Y la contraseña.** Argon2id ahora da 64 bytes en vez de 32. La primera mitad
sigue siendo la huella con la que se comprueba la contraseña. La segunda se
mezcla con la llave, y eso es lo que va al disco, en `cerrojo.sis`. Sin la
contraseña no hay llave, y sin llave lo guardado es ruido. Sin contraseña, la
llave va en `llave.sis` tal cual, y al poner `cerrojo` ese archivo se llena de
ceros.

**El modo invitado.** Cierra los programas, olvida la llave, el registro, el
portapapeles y las órdenes que escribiste, y a partir de ahí lo que guarden los
programas va a ocho huecos en la memoria del núcleo. Al disco no llega nada: la
petición se para antes de salir del núcleo. Se vuelve reiniciando, y `reinicia`
llena antes esos huecos de ceros.

![La pantalla de bloqueo: Intro sin escribir nada entra como invitado](capturas/dia-14-bloqueo.png)

**La seguridad.** La prueba automática guarda con `veces`, saca la llave de
`llave.sis` y descifra el archivo en Python, con un ChaCha20 propio y el BLAKE2b
de la biblioteca estándar: tiene que salir lo mismo, y con la clave de
`serpiente` no tiene que salir nada. Cambia un bit y mira que `veces` no recibe
nada; pone un archivo sin cifrar y lo mismo. Pone contraseña, saca la llave con
la biblioteca de referencia de Argon2 y comprueba que es la de antes y que
`llave.sis` ya no está. Y entra como invitado dos veces, con la orden y desde la
pantalla de bloqueo, guarda, lee, borra, intenta poner contraseña, y compara el
disco entero byte a byte con el de antes: idéntico.

**Lo que se aprende.** Hay dos sitios donde cifrar: en cada programa, como hace
`notas`, o en el núcleo, para todos. En el programa, uno que no se moleste guarda
en claro. En el núcleo, el programa ni se entera y no se lo puede saltar. `notas`
sigue con su cifrado, así que ahora va cifrada dos veces: con tu contraseña y con
la llave. Y si el núcleo le dice que alguien ha tocado su archivo, no lo pisa.

**Lo que costó.** El programa del disco no escribe más de 512 bytes, y el cifrado
añade 48. Subir ese tope tocaba el formato del disco, así que baja el de los
programas. Y el buzón que el núcleo comparte con el programa del disco: si se
cifra ahí mismo, el programa del disco ve el texto en claro un instante. Se cifra
en una página aparte del núcleo, y al buzón solo llega lo cifrado. La prueba de
la contraseña del día 12 pulsaba Intro nada más arrancar, y ahora eso, en la
pantalla de bloqueo, es entrar como invitado.

## Día 13: lo que copias solo lo ves tú, y se borra solo

![Copiado de la consola y pegado en cambiazo: la barra dice cuánto le queda y dónde lo pegaste](capturas/dia-13.png)

**Lo que hay.** Copiar y pegar. Arrastrando el ratón sobre un texto, en una
ventana o en la consola, lo marcas; Ctrl+C lo copia y Ctrl+V lo pega en la
ventana que tiene el teclado, como si lo escribieras tú. Nada más copiar, la
barra de arriba dice cuántos segundos le quedan, y a los 30 se llena de ceros.
Al bloquear la pantalla, también. Al pegar, la barra dice dónde, y el registro
apunta qué copiaste, de dónde y en qué ventana lo pegaste.

```
lanza cambiazo
portapapeles
teclado 1
registro
olvida portapapeles
```

`portapapeles` dice cuántas letras hay, de dónde salen y cuánto les queda, pero
no las enseña: para verlas, pégalas.

![El registro: qué copiaste, dónde lo pegaste y cuándo se borró solo](capturas/dia-13-registro.png)

**Lo que no hay, a propósito.** Una llamada para leer el portapapeles, o para
escribirlo. En Windows o en Linux con X11, cualquier programa lo lee cuando
quiere, sin que lo sepas, y lo cambia: hay programas que esperan a que copies la
dirección de un monedero para poner la suya. Aquí, a un programa solo le llega
lo que tú pegas en su ventana, cuando lo pegas. Ctrl+C y Ctrl+V los atiende el
núcleo, como Esc, y no le llegan a ningún programa. `cambiazo` lo intenta: pulsa
Ctrl+V haciéndose pasar por el teclado, y prueba todas las llamadas de la 17 a la
64 por si alguna lee lo copiado. Las 49 vuelven rechazadas.

Y pegar nunca pulsa Intro. Hay webs que esconden un salto de línea en lo que
copias para que, al pegarlo en una terminal, se ejecute sin que lo veas. En
FalOS las líneas que marcas se juntan con un espacio, así que lo pegado se queda
en la consola esperando a que tú le des a Intro.

**Lo que se aprende.** El teclado no sabía qué era Ctrl. Ahora el programa del
teclado se fija en cuándo lo pulsas y lo sueltas, los dos, el de la izquierda y
el de la derecha, y con C y V manda dos teclas nuevas que el núcleo se queda.
Copiar no necesita al programa: el texto de cada ventana ya lo guarda el núcleo,
porque el programa solo le manda letras. Y la cola de teclas de cada programa
pasa de 15 a 127, porque un pegado de 100 letras no cabía.

**La seguridad.** La prueba automática marca con el ratón una orden de la
consola, la copia y la pega dos veces: en la consola, donde mira que no se ha
ejecutado, y en `cambiazo`, que tiene que recibir esas 14 teclas y ni una más.
Mira que sus 49 intentos se han rechazado, espera 30 segundos y comprueba que ya
no hay nada que pegar. Luego pone contraseña, copia, bloquea, abre y mira que
tampoco.

**Lo que costó.** Mover el ratón en la prueba. El monitor de QEMU mueve el
ratón 1 a 1, pero si le pides un salto más grande que la pantalla, lo que sobra
se queda esperando y se come los movimientos siguientes. La prueba lo mueve a
trozos de 100. Copiar encima de algo ya copiado apuntaba en el registro
"borraste el portapapeles", que no habías hecho tú. Y una variable `lleno`, que
es lo mismo que la constante `LLENO` del disco, porque en Fal las mayúsculas no
cuentan: el compilador avisó.

## Día 12: FalOS pide contraseña, y tus notas ya no se pueden tocar sin que lo sepas

![FalOS bloqueado: pide la contraseña, y los programas siguen sin ver tus teclas](capturas/dia-12.png)

**Lo que hay.** Una pantalla de bloqueo. `cerrojo` le pone contraseña, y desde
ese momento FalOS arranca bloqueado, `bloquea` lo bloquea en el acto, y se
bloquea solo si pasan 5 minutos sin que toques el teclado ni el ratón.
Bloqueado, los programas siguen corriendo, pero no les llega ni una tecla ni un
clic, lo que pintan no sale en la pantalla, y lo que escribes no llega a la
consola: solo lo ve el núcleo, para comprobar la contraseña. Al abrir, te dice
cuántas contraseñas malas probó alguien mientras no estabas.

```
cerrojo
bloquea
registro
sin cerrojo
```

FalOS no guarda tu contraseña. Guarda su huella, sacada con Argon2id y una sal
al azar, en `cerrojo.sis`, que solo escribe el núcleo.

Y el cifrado de `notas`, más duro:

- **Argon2id en vez de 20.000 vueltas.** Es el que ganó el concurso de 2015 para
  guardar contraseñas, y el que usan los gestores de claves. Cada intento llena
  2 MB de memoria tres veces, así que probar contraseñas a ciegas ya no es solo
  cuestión de hacer cuentas deprisa. Para eso, un programa puede pedir ahora 2 MB
  de memoria de una vez, en una página grande.
- **Una firma.** La nota se cifra y luego se firma con BLAKE2b, con una clave que
  también sale de tu contraseña. Si alguien cambia un solo bit del disco,
  `notas` no la abre y te dice que la han tocado. Antes de mirar la firma mira un
  comprobante, para distinguir eso de equivocarte de contraseña.
- **Azar del procesador.** La sal y el número que no se puede repetir en cada
  guardado salen de RDRAND, el generador de azar que llevan los procesadores, en
  vez del reloj.

![notas se niega a abrir una nota a la que le han cambiado un bit](capturas/dia-12-tocada.png)

**Lo que se aprende.** BLAKE2b y Argon2id van con números de 64 bits que dan la
vuelta al pasarse, y Fal no tenía forma de hacer esas cuentas: revienta si un
número se sale, a propósito. Así que el compilador ganó unas pocas operaciones
que dan la vuelta, una para girar bits y dos para pedirle azar al procesador. Y
`usa`, para que el núcleo y `notas` compartan el mismo
[comun/cifrado.fal](comun/cifrado.fal) en vez de copiarlo.

**La seguridad.** Todo el cifrado está escrito a mano, así que no me lo creo
porque sí. Comparé BLAKE2b con el de Python y Argon2id con la biblioteca de
referencia en cinco casos distintos, de una pasada y de tres, de 8 bloques y de
2.040, y salida corta y larga, y daban lo mismo byte a byte. La prueba automática
hace lo mismo con lo que FalOS deja en el disco: saca la clave de la nota con
esa biblioteca, comprueba la firma, la descifra, y luego le cambia un bit y mira
que `notas` se niega. Con el cerrojo, mira que la huella es la que tiene que ser
y que la contraseña no está en el disco.

**Lo que costó.** Una variable llamada `nuevo`, que es una palabra de Fal: el
compilador la paró, como `igual` y `pregunta`. Al juntar el cifrado con el
núcleo, tres nombres coincidían con cosas del núcleo, `memoria`, `orden` y
`fila`, y los cambié en el archivo compartido. Y el procesador que QEMU pone si
no le dices nada no tiene RDRAND: la prueba automática arranca con `-cpu max`, y
sin él `notas` avisa y saca el azar de cuándo pulsas las teclas.

## Día 11: FalOS apunta quién ha tocado tus cosas, y recuerda lo que le dejas

![El registro: qué programa ha leído o guardado qué, cuándo, y qué decidiste tú](capturas/dia-11.png)

**Lo que hay.** Una orden nueva, `registro`, que dice qué programa ha leído o
guardado qué, y a qué hora. También apunta lo que decidiste tú: a quién dejaste
guardar y a quién no, a quién le diste el teclado, y con cuántas teclas tuyas se
cerró cada uno. Si un programa repite lo mismo, no llena la lista: se junta en
una línea con las veces.

```
lanza veces
deja siempre 1
registro
niega veces
```

Y dos piezas más:

- **Un reloj en la barra.** El núcleo lee el reloj de la placa una vez por
  segundo, lo pinta arriba y el registro apunta la hora con él. Va en UTC,
  porque ese reloj no sabe en qué país estás.
- **`deja siempre`.** `deja` da permiso hasta que el programa se cierra. `deja
  siempre` lo recuerda aunque reinicies, y no te vuelve a preguntar. `permisos`
  dice quién lo tiene, y `niega` con su nombre se lo quita, aunque no esté
  abierto.

![Después de reiniciar, veces guarda sin volver a preguntar, y el registro lo cuenta](capturas/dia-11-siempre.png)

**Lo que se aprende.** Un registro de lo que haces también es un dato tuyo, y
de los que más dicen. Por eso este vive solo en memoria: no se escribe en el
disco, se borra al apagar, y ningún programa tiene una llamada para leerlo. Lo
lees tú, desde la consola. La prueba automática lo busca en el disco después de
usarlo, y no puede estar.

**La seguridad.** La lista de quién guarda siempre sí va al disco, en
`permisos.sis`, porque si no, no sobreviviría a un reinicio. La escribe el
núcleo, y ningún programa la puede tocar: el archivo de un programa se llama
siempre como él más `.dat`, y ese nombre lo pone el núcleo, no el programa. Al
arrancar, FalOS la lee y mira que solo haya nombres y saltos de línea. Si
encuentra cualquier otra cosa, la tira entera y vuelve a preguntar. La prueba
automática le mete un byte raro y mira que pregunta.

**Lo que costó.** Para ver si una línea del registro repetía la anterior usé una
variable llamada `igual`, que es una palabra de Fal: el compilador la paró, como
`pregunta` ayer. Y una trampa en la prueba, que vi antes de subirla: en el bash
de GitHub, un `! grep` que falla no para el paso. La comprobación de "no vuelve
a preguntar" se habría quedado en verde aunque volviera a preguntar.

## Día 10: notas cifradas con tu contraseña, y FalOS te dice quién usa el disco

![El bloc de notas acaba de guardar, y la barra dice quién está escribiendo en el disco](capturas/dia-10.png)

**Lo que hay.** Un bloc de notas, `notas`. Al abrirlo por primera vez te pide
que elijas una contraseña y la repitas. Lo que escribes se guarda en el disco
cifrado con ChaCha20, el mismo cifrado que usan TLS y WireGuard, con una clave
que sale de tu contraseña. Con la tecla Fin se guarda. La siguiente vez que lo
abres, sin la contraseña no hay notas.

```
lanza notas
teclado 1
lee notas.dat
```

`lee notas.dat` enseña lo que hay de verdad en el disco: ruido. La prueba
automática lo descifra con un ChaCha20 escrito aparte, en Python, y comprueba
dos cosas: que con la contraseña buena sale el texto, y que el texto no está en
ningún byte del disco.

![Lo que guarda notas, leído tal cual del disco](capturas/dia-10-disco.png)

Y hay tres piezas más:

- **La barra dice quién usa el disco.** Cuando un programa lee o escribe, el
  núcleo lo pinta arriba durante tres segundos, con un cuadro del color de su
  caja: "notas escribe en el disco". Es lo mismo que el punto verde del móvil
  cuando algo usa la cámara. Lo pinta el núcleo después de las ventanas, así que
  ningún programa lo puede tapar ni fingir.
- **Lo que deja un programa se borra.** Cuando se cierra, cada página de memoria
  que usó se llena de ceros antes de volver a la lista de libres. Antes se
  borraba al prestarla a otro, y entre medias se quedaba ahí, con la clave de
  `notas` dentro.
- **El índice del disco ya ocupa dos sectores.** Estaba en 476 de 512 bytes, y
  no cabían a la vez el récord de la serpiente, las veces y las notas. Ahora son
  1.024. Un disco del formato viejo se rechaza en vez de pisarse: la primera
  línea dice `FALDISC2`.

**Lo que se aprende.** Una contraseña no es una clave. ChaCha20 necesita 32
bytes al azar, y una contraseña son unas pocas letras que se pueden adivinar. Lo
que se hace es pasarla por una función lenta a propósito: aquí son 20.000
vueltas de ChaCha20, unos cuatro segundos en QEMU. A ti te cuesta esperar una
vez. A quien prueba contraseñas una detrás de otra le cuesta lo mismo por cada
intento.

Y otra que parece un detalle: cada vez que guardas, el cifrado usa un número
distinto, que se apunta delante. Si dos versiones de la nota se cifraran igual,
juntándolas se podría quitar el cifrado sin saber la contraseña. Para saber si
la contraseña es la buena, delante del texto va cifrado "FalOS ok": si al
descifrar no sale eso, no es.

**La seguridad.** Al disco, y al programa que escribe en él, solo les llega el
ruido, y antes de guardar FalOS te pide permiso, como ayer. Lo que sí ve las
letras es lo que las pinta: el núcleo las pone en la ventana, y el programa de
la pantalla las dibuja. Eso no lo arregla cifrar el disco. Después de calcular la clave, `notas` llena de ceros la
contraseña que escribiste.

**Lo que costó.** Fal no tenía operaciones de bits, y ChaCha20 está hecho de
tres: sumar dando la vuelta a los 32 bits, el o exclusivo y girar. Ahora Fal
tiene `suma_doble`, `o_exclusivo` y `gira_doble`, y fuera de los 32 bits
revientan en vez de recortar en silencio. Se prueban con los números del RFC
8439, el que define ChaCha20.

La primera ventana decía "Tu contrase a". Una ñ en un texto de Fal son dos
bytes, y la ventana pinta una casilla por byte: el programa tiene que pasarla a
la letra de la pantalla antes. Y el parámetro de la pregunta se iba a llamar
`pregunta`, que es una palabra de Fal: lo paró el compilador, otra vez.

## Día 9, por la tarde: nada se guarda sin preguntarte

![FalOS pregunta antes de dejar guardar a un programa, y olvida borra con ceros](capturas/dia-9-permiso.png)

**Lo que hay.** Me aburría y me apeteció ir adelantando. Esta mañana un programa
podía guardar en su archivo sin que tú lo supieras. Ahora no: la primera vez que
lo intenta, FalOS te lo dice, con cuántos bytes y en qué archivo, y el programa
se queda esperando hasta que contestes.

```
deja 1
niega 1
olvida veces
```

`deja` le da permiso hasta que se cierre, y `niega` se lo quita, también a
mitad. Si le dices que no, la serpiente lo cuenta en la pantalla: "nuevo mejor,
no me dejas guardarlo". Y `olvida X` borra lo que guardó X.

**Lo que se aprende.** Borrar un archivo, en casi todos los sistemas, es quitarlo
de la lista. Lo que había escrito se queda en el disco hasta que otro archivo
caiga encima, y por eso existen los programas que recuperan fotos borradas. Con
`olvida`, el programa del disco primero llena de ceros el sitio donde estaba, y
después lo quita del índice. La prueba automática mira ese sector después, byte
a byte, y tiene que estar a cero.

**La seguridad.** El permiso lo das tú, desde la consola, y un programa no puede
dárselo a sí mismo: no puede escribir órdenes, eso ya lo intentó `impostor` el
día 5. Leer lo suyo no pide permiso, porque solo puede haberlo escrito si se lo
diste antes.

**Lo que costó.** La pregunta sale en la consola mientras quizá estás escribiendo
otra orden. Se hace igual que cuando se cierra un programa: se limpia el renglón,
se escribe el aviso, y lo que llevabas escrito vuelve debajo. Y de paso salió un
fallo viejo: en `tareas`, "esperando trabajo" llegaba justo hasta la columna
siguiente y se pegaba a los segundos.

## Día 9: FalOS escribe en el disco, y la serpiente se acuerda de tu récord

![La serpiente acaba de guardar el récord en el disco](capturas/dia-9.png)

**Lo que hay.** Hasta ayer, el disco solo se leía. Hoy un programa puede guardar
algo, y que siga ahí después de apagar. La serpiente lo usa para el récord:
cuando lo superas, lo escribe en el disco, y la próxima vez que arranca FalOS,
aunque sea desde cero, el marcador ya dice cuál era.

![Después de apagar y volver a arrancar, la serpiente se acuerda](capturas/dia-9-vuelve.png)

Hay dos llamadas nuevas: una para guardar hasta 512 bytes de la página de
trabajo del programa, y otra para traerlos de vuelta. Y un programa nuevo,
`veces`, que cuenta cuántas veces lo has lanzado. Es el ejemplo más corto que
hay de las dos.

```
lanza veces
disco
lee veces.dat
```

**Lo que se aprende.** En Windows, en macOS y en Linux, un programa que abres
puede escribir en casi cualquier archivo tuyo: tus fotos, tus documentos, los
de otros programas. Por eso un ransomware puede cifrarte la carpeta entera sin
pedir permiso a nadie. Android e iOS lo hicieron al revés: cada aplicación tiene
su propio cajón, y lo de fuera hay que pedirlo.

FalOS va por ahí, y más estrecho todavía. Un programa no elige dónde escribe.
Pide guardar, y el núcleo pone el nombre: el del programa, con `.dat` detrás.
`serpiente` escribe en `serpiente.dat` y no puede escribir en otro sitio, porque
no hay forma de decírselo.

**La seguridad.** El que escribe de verdad es el programa del disco, el mismo
que ya leía, sin permisos y con sus ocho puertos. Y solo escribe archivos que
acaban en `.dat`: ni el núcleo le puede pedir que pise un programa.

Antes de escribir, lee el índice entero, y si no lo entiende, no toca nada. Si
el sitio donde estaba el archivo cae encima de otro, lo escribe al final, en
espacio libre. Si el índice está lleno, contesta con un error. Y escribe en
orden: primero los datos y después el índice, para que un apagón entre medias
no deje el índice señalando a algo escrito a medias.

La prueba automática le conecta tres discos preparados para que se equivoque:
uno con el índice roto, otro lleno, y otro en el que `veces.dat` dice estar
justo encima de `veces.prg`, su propio programa. En los dos primeros comprueba
que el disco sigue igual byte a byte. En el tercero, que el programa sigue
entero y el número se ha guardado en otro sitio.

**Lo que costó.** Un programa pide guardar desde dentro de una llamada al
sistema, con las interrupciones cerradas. Y quien escribe es otro programa, que
para hacerlo necesita que le toque el procesador. Si el núcleo esperase ahí
dentro, esperaría para siempre. Así que no espera: deja al programa dormido,
`con el disco` en la lista de `tareas`, y el trabajo lo hace la consola en
cuanto está libre. Cuando acaba, despierta al programa con la respuesta.

Y los nombres, otra vez. La llamada para traer lo guardado se iba a llamar
`RECUPERA`, y el núcleo ya tenía una función `recupera`: la de la flecha de
arriba, que trae la orden anterior. Y `NUEVO`, para el índice que se está
montando, es una palabra de Fal. Las dos las paró el compilador.

## Día 8: un juego escrito en Fal, y el teclado es de quien tú digas

![La serpiente, en su ventana, con el teclado](capturas/dia-8.png)

**Lo que hay.** El primer juego de FalOS: una serpiente que crece cada vez que
come. Es un programa de Fal como los demás, de [320 líneas](programas/serpiente.fal),
que sale del disco, corre en el anillo 3 sin permisos y vive en su ventana.

```
lanza serpiente
teclado 1
```

Para jugar, hay que darle el teclado: con un clic en su ventana o con
`teclado N`. Mientras lo tiene, su título dice `tiene el teclado`, y lo que
escribes le llega a él y a nadie más. Esc lo devuelve a la consola.

Hasta ayer, los programas no podían leer teclas. Hoy pueden, y con eso vino lo
demás que un juego necesita: pedir una ventana más grande, poner una letra de
color en una casilla concreta y una página de memoria para apuntar dónde está
cada trozo de la serpiente.

**Lo que se aprende.** En [X11](https://es.wikipedia.org/wiki/X_Window_System), el
sistema de ventanas que ha usado Linux durante décadas, cualquier programa con
una ventana puede leer lo que escribes en las demás. No hace falta ningún
permiso especial: basta con preguntar. Es una de las razones por las que existe
Qubes, y por las que Linux se está pasando a Wayland.

En FalOS, la tecla que pulsas la recibe el programa del teclado, se la da al
núcleo, y el núcleo decide a quién va. Solo a uno: al que tú le has dado el
teclado, o a la consola. Los demás no la ven, ni siquiera saben que has pulsado
algo.

**La seguridad.** Volvamos a `disfraz`, el que se hace pasar por FalOS y te pide
la contraseña. Hoy sí intenta leer lo que escribes. Si lo lanzas y escribes tu
contraseña en la consola, no le llega nada:

![disfraz pide la contraseña, pero no recibe ninguna tecla](capturas/dia-8-disfraz.png)

Lo que hace falta para que le llegue es que tú le des el teclado. Y entonces su
título dice `disfraz tiene el teclado`, con el color de su caja. Eso lo pinta el
núcleo, no él.

Un programa no puede pedir el teclado, ni quitárselo a otro. Y Esc no le llega
nunca a ningún programa: la atiende el núcleo antes que nadie. Es la misma idea
que Ctrl+Alt+Supr en Windows, que por eso se pedía antes de escribir la
contraseña: ningún programa puede capturar esa combinación, así que si la pulsas,
quien te contesta es el sistema.

Dentro de su ventana, un programa pinta lo que quiera, y el núcleo mira cada
casilla que pide: que caiga dentro de su rectángulo, que el color exista, que la
letra se pueda pintar. Lo que no puede es salirse, ni tocar el borde.

**Lo que costó.** Cada letra de FalOS mide 12 por 24 píxeles, el doble de alta
que de ancha. La primera serpiente estaba hecha de rectángulos altos y parecía
un código de barras. Ahora cada casilla del juego son dos letras juntas, y sale
cuadrada.

Los programas no tienen listas: Fal sin sistema debajo no sabe pedir memoria
mientras corre. Así que cada programa tiene ahora una página de trabajo, y ahí
apunta la serpiente sus trozos. El juego sabe de memoria dónde está esa página,
y si se saliera de ella, el procesador lo pararía.

Y las mayúsculas, otra vez. `duerme` era una función y `DUERME` el número de la
llamada para dormir, y `comida` y `COMIDA` también chocaban. Las dos las cazó el
compilador antes de arrancar, gracias al aviso que se le añadió el día 6.

## Día 7: cada programa en su ventana, del color de su caja, y ratón

![FalOS con cuatro programas, cada uno en su ventana](capturas/dia-7.png)

**Lo que hay.** Cada programa sale ya en su propia ventana, con el borde y el
título del color de su caja: verde el 1, amarillo el 2, lila el 3 y cian el 4. Las
ventanas se mueven arrastrando el título con el ratón, se traen delante con un clic
y se cierran con la x roja, que cierra también el programa. Cuando un programa
termina o FalOS lo cierra, su ventana se queda en gris, para que se pueda leer lo
último que dijo.

![Una ventana arrastrada abajo y otra cerrada con el ratón](capturas/dia-7-raton.png)

**Lo que se aprende.** La idea es de [Qubes OS](https://www.qubes-os.org). Allí
cada ventana lleva el color de la máquina virtual de la que sale, y ese borde no lo
pinta el programa: lo pinta el sistema. Si una ventana roja te pide la contraseña
del banco, sabes que no es tu banco, aunque se le parezca en todo.

En FalOS pasa lo mismo. Un programa solo puede mandarle letras al núcleo, y el
núcleo las pone dentro de su ventana. El borde, el título y el número los pinta el
núcleo, y el programa no tiene forma de salir de su rectángulo. `disfraz` lo
intenta: dice que es FalOS y que tu sesión ha caducado. Pero su ventana dice
`disfraz`.

![disfraz se hace pasar por FalOS, pero su ventana dice quién es](capturas/dia-7-disfraz.png)

**La seguridad.** El ratón y el teclado llegan por el mismo chip, el 8042, y los
dos por el puerto 96. Ese chip tiene otro puerto, el 100, y con él se puede
reiniciar el ordenador. Por eso el programa del teclado no lo tiene: el ratón lo
enciende el núcleo al arrancar, y cuando llega un byte, el núcleo sabe por la
interrupción si viene del teclado o del ratón, y se lo dice al programa. Así el
programa del teclado sigue con un solo puerto, y entiende los dos.

Lo que ese programa entrega es cuánto se ha movido el ratón y qué botones lleva
pulsados, nada más. Dónde está la flecha, qué ventana hay debajo y qué significa un
clic lo decide el núcleo. Si el programa se cuelga, FalOS lanza otro y el ratón
sigue funcionando.

Y hay un límite que conviene decir. Quien enseña los bordes es el programa de la
pantalla, que tampoco es de fiar: el núcleo decide los colores, pero lo pinta él.
Los bordes te protegen de los programas, todavía no de ese.

En modo de texto, sin gráficos, también hay ventanas: los bordes son los caracteres
de caja de siempre y la flecha es una casilla con los colores al revés.

![Las mismas ventanas en modo de texto](capturas/dia-7-texto.png)

**Lo que costó.** Lo que dio guerra fueron los nombres. El compilador paró dos
veces: `ventana_acabada` era una función y
`VENTANA_ACABADA` una constante, y en Fal las mayúsculas no importan, así que eran
el mismo nombre. Esta vez lo dijo el compilador antes de arrancar, y no una
pantalla en negro.

La letra tampoco tenía las líneas para dibujar cajas, y hubo que añadirle seis
caracteres. Y en modo de texto, un fondo de color claro parpadea, porque así lo
decidieron los PC de los ochenta: FalOS apaga ese parpadeo al arrancar.

## Día 6: los programas salen del disco, y FalOS dibuja su propia letra

![FalOS en modo gráfico](capturas/dia-6.png)

**Lo que hay.** Se acabó la pantalla de 1981. FalOS ya pinta píxeles: 960 por 600,
con 32 bits por píxel, y una letra que no viene de ningún sitio. Cada carácter
está dibujado en [un archivo de texto](controladores/letra.txt), con puntos
y almohadillas, en una rejilla de 6 por 12. Son 119. Al arrancar, FalOS los agranda
al doble y redondea las esquinas.

Quien pinta tampoco va dentro del núcleo. Es el tercer programa sin permisos,
como el teclado y el disco. Con `cuelga pantalla`, la imagen se congela un segundo
y vuelve. Nada de lo escrito se pierde, porque lo que hay que pintar lo guarda el
núcleo en una página que ese programa solo puede leer.

![La pantalla se cuelga, se rompe y vuelve](capturas/dia-6-pantalla.png)

Y los programas ya no van metidos en FalOS. Están en el disco, como archivos.
`lanza cuenta` los busca, los trae y les monta su caja. Lo único que FalOS lleva
dentro son los tres controladores que necesita para ver, oír y leer.

![Lo que hay en el disco](capturas/dia-6-disco.png)

**Lo que se aprende.** Hasta hoy, FalOS se fiaba de lo que ejecutaba, porque lo
llevaba compilado dentro. Un archivo de un disco es otra cosa: lo ha podido escribir
cualquiera. Y lo primero que se lee de un programa es su cabecera, cuatro números
en los que el propio programa dice cuánto ocupa, cuánta memoria quiere y por dónde
empieza. Es decir, le estás preguntando al desconocido quién es.

Un cargador que se lo cree es uno de los fallos más viejos que hay. Por eso `haz_disco`
mete en el disco cinco archivos hechos para engañar a FalOS:

![FalOS se niega a cargar cinco archivos](capturas/dia-6-mentiras.png)

`gigante` dice que necesita un terabyte. `fuera` dice que empieza dentro del núcleo.
`corto` está a medias. `carta` ni siquiera es un programa. Y `desborda` es el bueno:
dice que ocupa 9.223.372.036.854.775.807 bytes, el número más grande que cabe. Si
FalOS sumara algo a ese número para calcular cuántas páginas hacen falta, la cuenta
se saldría, y Fal pararía el sistema entero. Un archivo tumbaría el núcleo sin
ejecutar ni una instrucción. Por eso primero se compara con el tope y solo después
se hace ninguna cuenta.

**La seguridad.** Hay un detalle que no se ve. La cabecera llega por una página que
FalOS comparte con el programa del disco, y ese programa no es de fiar: podría
cambiar los números justo después de que FalOS los mire. Por eso FalOS los copia una
vez y ya solo usa su copia. Es un fallo con nombre propio, se lee en un momento y se
usa en otro, y lo que lo evita es una línea aburrida.

Al programa de la pantalla se le da lo justo: los puertos para encender los gráficos
y la imagen. No toca el bus PCI, que le daría poder sobre todos los aparatos: esa
dirección la busca el núcleo al arrancar y se la deja puesta. Y la página con el
texto que hay que pintar la tiene de solo lectura.

Después de cargar y cerrar programas y de rechazar los cinco archivos, FalOS sigue
usando la misma memoria prestada que al arrancar: 760 KB.

**Lo que costó.** La pantalla salió negra, y el programa que la pinta se reiniciaba
cientos de veces sin decir por qué. Era la misma trampa del día 2: en Fal las
mayúsculas no importan, así que `SUBIDAS` y `subidas` eran la misma variable. Una
variable nueva tapaba la constante, y el programa reventaba al primer pintado. FalOS
lo relanzaba, y reventaba otra vez.

A la tercera vez, el problema ya no es mío, es del lenguaje: antes de esta fueron
`MARCO` y `HISTORIAL`. Así que Fal ahora avisa cuando una variable pisa una constante
escrita con otras mayúsculas. Con el código del día 2 caza `HISTORIAL`, y si vuelvo a
meter `subidas`, lo caza también. Y en el FalOS de hoy encontró otro: `pagina` pisaba
`PAGINA` en `sistema.fal`. Esta vez no rompía nada, por suerte. La prueba automática
ahora falla si sale ese aviso.

Luego el aviso rojo. Si el núcleo se para con los gráficos puestos, tiene que volver al
modo de texto para contarlo, o verías una pantalla congelada. Apagar los gráficos
no basta: al encenderlos, la tarjeta había cambiado una docena de registros y
no los devuelve. Además, la letra del modo de texto vive en la misma memoria que
la imagen, y pintar encima la borraba. Por eso FalOS deja libres las primeras 70
filas de esa memoria.

Y lo mejor del día lo encontró la prueba automática, no yo. En mi ordenador todo iba
bien. En GitHub, con tres `bucle` gastando procesador, `lanza larga` fallaba y el
disco se reiniciaba dos veces. Esos programas no hacían nada prohibido, solo gastar
su turno. Pero el disco se quedaba con un cuarto del procesador, tardaba más de un
segundo en contestar, y el vigilante lo daba por colgado. Un programa sin ningún
permiso podía dejar a FalOS sin disco. El vigilante miraba el reloj de la pared. Ahora
solo cuenta el tiempo en que el controlador pudo contestar y no lo hizo: si no le han
dado turno, no está colgado.

Fal también ha crecido hoy: sabe hablar de 16 y de 32 bits con los aparatos, copiar
memoria de golpe sin saltarse las comprobaciones, meter un archivo en un programa
y compilar programas desde otro programa de Fal, que es lo que hace `haz_disco`.

## Día 5: el teclado sale del núcleo, y si se cuelga, vuelve

![FalOS lanza otro teclado después de que el suyo se cuelgue](capturas/dia-5.png)

**Lo que hay.** El teclado ya no va dentro del núcleo. Es un programa normal, en
el anillo 3, sin permisos, y traduce las teclas él solo: la ñ, las tildes, AltGr.
El núcleo solo le avisa de que ha llegado algo, y recibe la letra ya hecha.

Con `cuelga teclado` se queda dando vueltas a propósito. Dejas de poder escribir,
pero `cuenta` sigue contando abajo. Al segundo, FalOS se da cuenta, lo cierra y
lanza otro en menos de 10 ms. Lo que habías escrito mientras tanto aparece solo.

Con `rompe teclado`, intenta apagar el ordenador. No puede: el procesador solo le
deja tocar el puerto 96, y apagar es el 100, justo al lado. Se cierra, se lanza
otro, y sigues escribiendo.

![El teclado intenta apagar el ordenador y el procesador lo para](capturas/dia-5-permisos.png)

Y FalOS ya lee un disco. `disco` enseña lo que hay, y `lee carta.txt` saca un
archivo. Eso también lo hace un programa sin permisos, que solo toca los ocho
puertos del disco.

![Una carta leída del disco](capturas/dia-5-disco.png)

Dos programas nuevos lo intentan por las malas. `fisgon` quiere leer el teclado,
como haría un programa que te roba las contraseñas, y dura lo que tarda en tocar
el puerto. `impostor` quiere escribir `reinicia` haciéndose pasar por ti: lleva
decenas de intentos y no ha entrado ni una letra.

![fisgon e impostor](capturas/dia-5-espias.png)

**Lo que se aprende.** Un controlador es un programa que habla con un aparato, y
en casi todos los sistemas va dentro del núcleo, con todos los permisos. Por eso
un fallo en el de la tarjeta gráfica te da una pantalla azul. En un micronúcleo
va fuera, y un fallo ahí se queda ahí.

Y hay una pregunta que parece tonta: ¿cómo sabes que un programa se ha colgado?
No lo sabes, solo puedes decidir cuánto esperar. FalOS mira cuánto lleva
despierto sin volver a pedir trabajo, y a partir de 1 s lo da por muerto.

**La seguridad.** Desde el día 3, un programa no podía tocar ningún puerto, porque
le quitamos el mapa al procesador. Ahora ese mapa existe, con 65.536 bits, uno por
puerto, y nace todo cerrado. Es uno solo para todos, así que FalOS lo cambia cada
vez que cambia de programa. Lo que abre para el teclado solo vale mientras corre
el teclado.

El disco es lo más peligroso de hoy, porque lo que hay dentro lo puede haber
escrito cualquiera. Leerlo es exactamente cómo se cuelan muchos ataques. Por eso
quien lo lee no es el núcleo: si un disco trae un archivo con un tamaño absurdo,
el que se lo traga es un programa sin permisos. El núcleo solo recibe un número
que comprueba y una página que no puede desbordar. Lo probé con discos hechos
para romperlo: números gigantes, nombres sin fin, un índice sin saltos de línea,
ruido puro. Ninguno pasó de ahí.

**Lo que costó.** Lo mejor de hoy son los dos fallos que encontré, porque eran
míos y llevaban días ahí.

Si escribías 17 órdenes distintas, FalOS se paraba. Era del día 2. En Fal, las
mayúsculas no importan, así que `HISTORIAL`, el tope, y `historial`, donde se
guardan, eran la misma variable. El tope no existió nunca.

Y cualquier programa podía parar el sistema entero escribiendo una línea larga
en el cuarto renglón. Era del día 3. Un `para cada` que va de 81 a 80 no se
detiene: cuenta hacia atrás. Se salía de la pantalla, y Fal paró el núcleo.

Las dos veces, Fal hizo lo que debe: parar y decir en qué línea, en vez de seguir
escribiendo donde no toca. En C serían dos agujeros. Aquí fueron dos pantallas
rojas. Pero también dos fallos, y el segundo lo podía provocar un programa sin
permisos. Los dos están ahora en la prueba automática. Hasta hoy creía que ningún
programa podía tumbar FalOS, y era porque no lo había probado bien.

Y el teclado no volvía después de colgarse. El aparato avisa una vez, y si nadie
recoge la tecla, no vuelve a avisar: el programa nuevo se quedaba esperando un
aviso que ya había pasado. Ahora FalOS recuerda que quedó una tecla sin leer.

## Día 4: los programas hablan, si tú les dejas

![curioso consigue el secreto de caja](capturas/dia-4.png)

**Lo que hay.** Los programas se pueden mandar mensajes, y para eso necesitan
permiso. Tres programas lo enseñan:

- `caja` guarda un secreto, y lo cuenta si le preguntan.
- `curioso` pregunta cada segundo.
- `ladron` prueba miles de llaves a ver si alguna abre algo.

Al lanzarlos, nadie puede hablar con nadie. `curioso` dice que no tiene permiso,
y `ladron` lleva miles de intentos sin abrir nada.

![Nadie puede hablar con nadie](capturas/dia-4-sin-permiso.png)

Con `permite 2 1`, `curioso` ya puede preguntar a `caja`, y al segundo siguiente
sale el secreto en la pantalla. Con `prohibe 2 1`, deja de poder en el acto, sin
reiniciar nada y sin que el programa pueda hacer nada por evitarlo. Y `permisos`
enseña quién puede qué, y cuántas preguntas le han rechazado a cada uno.

![La orden permisos](capturas/dia-4-permisos.png)

Se hace como en seL4: el que pregunta se queda parado hasta que le contestan, y
el núcleo le pasa el turno directamente al otro. No hay cola de mensajes ni
memoria compartida. Un mensaje es un número de 64 bits y viaja en un registro,
así que el núcleo sigue sin leer nunca la memoria de un programa. Una pregunta y
su respuesta tardan tan poco que caben unas 42.000 por segundo, en un ordenador
emulado.

**Lo que se aprende.** Hay dos maneras de decidir quién puede qué. Una es la
lista de invitados: el portero mira quién eres y si estás en la lista. La usan
Windows y Linux, y la pregunta siempre es "¿quién eres?". Por eso un programa
que lanzas tú puede leer todos tus archivos: es tú.

La otra es la llave. Nadie mira quién eres: si tienes la llave, abres. Eso es
una **capacidad**, y es la idea de seL4. Un programa no tiene nada al nacer, y
nada que no le hayan dado. Lo que no le han dado no es que esté prohibido: es que
no tiene forma de nombrarlo.

**La seguridad.** Las llaves no están en la memoria del programa, sino en la del
núcleo. El programa solo dice "la llave número 1", y ese número solo significa
algo en su propia tabla. Si no hay llave ahí, no hay nada que forzar: `ladron`
prueba los números uno a uno, negativos y gigantes incluidos, y lo único que
consigue es que el contador de rechazos suba.

Y hay una trampa clásica. Si cierras `caja` y lanzas otro programa que cae en su
mismo sitio, una llave vieja abriría al nuevo, que no tiene nada que ver. Por eso
cada programa que arranca lleva un número de generación, y la llave guarda el
suyo: si no coincide, no abre. Lo mismo si el programa ya no existe.

Lo probé con programas hechos para atascarlo: uno que escucha y nunca contesta,
otro que contesta sin que le pregunten, otro que deja a uno esperando y se pone a
escuchar a otro, y dos que se preguntan el uno al otro hasta quedarse los dos
parados para siempre. Eso último no se puede evitar, porque es culpa de ellos,
pero no arrastra a nadie más: `tareas` los enseña esperando, y `para` los cierra.
Al cerrar a quien te tiene esperando, te despiertan con un error, y no te quedas
ahí para siempre.

**Lo que costó.** `pregunta` es una palabra de Fal, la que lee del teclado, así
que mi primera versión no compilaba. Cuando alguien escucha dos veces seguidas,
el que esperaba del primer mensaje se quedaba colgado para siempre. Lo vi
pensando qué haría un servidor malo: ahora le llega un error. Y el núcleo ha
crecido a más de 2.000 líneas: en un micronúcleo de verdad, todo lo que se pueda
tiene que salir de ahí. Es lo siguiente.

## Día 3: varias cosas a la vez, y programas sin permisos

![apaga intenta apagar el ordenador](capturas/dia-3.png)

**Lo que hay.** FalOS corre programas, varios a la vez, y sigue atendiéndote
mientras tanto. `lanza cuenta` y `lanza primos` se ponen a trabajar abajo, cada
uno en su línea, y tú sigues escribiendo arriba.

Y esos programas no tienen permisos. `apaga` tiene exactamente esta línea:

```
pon_en_puerto con 100 y 254
```

Es la misma que usa la orden `reinicia`. Cuando la escribe FalOS, el ordenador
se reinicia. Cuando la intenta `apaga`, el procesador la para antes de
ejecutarla, FalOS cierra el programa y todo lo demás sigue en marcha. `espia`
intenta leer la memoria de FalOS, y le pasa lo mismo.

Las órdenes nuevas:

- `programas`: los que lleva dentro.
- `lanza X`: pone a correr X.
- `tareas`: lo que está corriendo, en qué estado y cuánto procesador lleva.
- `para N`: cierra la tarea N.

**Lo que se aprende.** Un procesador tiene una sola mano: hacer dos cosas a la
vez es un truco. Cien veces por segundo, el reloj lo interrumpe. FalOS guarda
los registros del programa que corría, deja los de otro y sigue. El programa
no se entera. Y si un programa no suelta el procesador nunca, da igual: nadie
le pide permiso para quitárselo. `bucle` es un `mientras verdadero` vacío, y
puedes seguir escribiendo como si nada.

![bucle no suelta el procesador, y da igual](capturas/dia-3-bucle.png)

El procesador tiene cuatro anillos de permisos, y casi nadie usa más de dos: el
núcleo en el 0, los programas en el 3. Desde el 3 no se puede tocar un aparato,
cerrar las interrupciones, parar la máquina ni cambiar las tablas de páginas.
La única salida es una puerta: una instrucción que salta a un sitio fijo del
núcleo. Eso es una llamada al sistema, y hay cinco: salir, escribir una letra,
ceder el turno, preguntar la hora y dormir.

**La seguridad.** Cada programa tiene sus propias tablas de páginas, así que
ve su memoria y nada más. Su código es de solo lectura, y sus datos no se
pueden ejecutar. La página que el procesador usa para entrar en el núcleo es
aparte, y al cerrarlo, todo lo suyo vuelve al repartidor, que lo entrega en
blanco.

![espia intenta leer la memoria de FalOS](capturas/dia-3-espia.png)

Y lo más importante no es lo que hace el programa, sino lo que hace el núcleo
con lo que le llega. Todo lo que entra por una llamada al sistema es hostil.
En Fal, una cuenta que se sale para el sistema entero: si `dormir` sumara sin
mirar el número que le pasan, un programa podría tumbar a FalOS con solo pedir
dormir un número gigantesco. Ahora se mira cada dato antes de usarlo, y las letras van de
una en una para que el núcleo no tenga que leer nunca la memoria de un programa.

Lo probé con programas hechos para romperlo: pintar en la pantalla directamente,
leer el teclado, cambiar las tablas de páginas, reescribir su propio código,
desbordar su pila y pasar números absurdos en cada llamada. Ninguno tumbó nada.

**Lo que costó.** Cada interrupción se atiende en una pila aparte, una sola
para todo el sistema, igual que en seL4, y Fal ha tenido que aprender a saltar
de una a otra. La comprobación de "te has quedado sin pila" era una constante;
ahora depende de en cuál estés.

Hay dos trampas que no avisan. El procesador mira un mapa para saber qué puertos
puede tocar un programa, y si no le dices dónde está, cree que empieza en el
byte 0 de una tabla llena de ceros, y un cero significa "permitido". Quité esa
línea para comprobarlo, y `apaga` reinició el ordenador de verdad. Y un
programa puede poner al revés una bandera del procesador que el núcleo da por
hecho: al borrar su memoria, el núcleo iría hacia atrás, pisando lo que el
programa quisiera.

El primer intento reinició la máquina sin decir nada. Era una errata mía: le
había puesto el programa en el segundo giga en vez de en el primero. El registro
de QEMU lo dijo en un minuto: fallo de página, luego fallo doble, luego fallo
triple. El tercero es el que reinicia.

Y Fal no distingue mayúsculas: la constante `MARCO` y la variable `marco` eran
la misma, y el compilador me lo dijo con otra pareja que había escrito igual.

## Día 2: la memoria, y escribir como en una terminal de verdad

![La orden memoria](capturas/dia-2.png)

**Lo que hay.** FalOS sabe cuánta memoria tiene y quién la usa. La orden
`memoria` lo enseña: de 127 MB, todo FalOS (su código, su pila y sus tablas)
ocupa 524 KB. Y la reparte: quien necesita memoria pide una página de 4 KB,
y cuando acaba, la devuelve.

Y ya se escribe como en cualquier terminal: las flechas mueven el cursor
por lo que has escrito, Inicio y Fin te llevan a los extremos, Supr borra
hacia delante, y las flechas de arriba y abajo traen las órdenes de antes.

**Lo que se aprende.** Un sistema operativo no sabe al arrancar cuánta
memoria tiene. Se lo dice quien lo carga: deja en un registro del procesador
la dirección de una lista con los trozos de memoria y de qué es cada uno.
Hay agujeros: entre los 640 KB y el primer mega no hay memoria, sino la
pantalla y la BIOS. Es una herencia del primer PC de IBM, de 1981, que dejó 640 KB
para los programas y puso todo lo demás justo encima.

**La seguridad.** Cada página que FalOS presta, la entrega borrada. Si no,
el siguiente que la pidiera podría leer lo que dejó el anterior: contraseñas,
claves, lo que fuera. La orden `memoria` lo comprueba cada vez: presta una
página, escribe en ella, la recupera, se la presta a otro y mira que llega en
blanco. Y devolver dos veces la misma página para el sistema en seco, con la
pantalla roja: en C, ese descuido es uno de los agujeros de seguridad más
conocidos.

**Y el procesador vigila.** Al final del día, una cosa más: FalOS monta sus
propias tablas de páginas, la lista que el procesador consulta en cada acceso
a memoria para saber qué se puede hacer con cada página. Con ellas:

- su propio código es de solo lectura, y nadie lo puede cambiar mientras
  corre, ni siquiera FalOS;
- los datos no se pueden ejecutar, que es la defensa contra el truco clásico
  de colar código en la memoria y saltar a él;
- la dirección 0 no existe.

![Escribir encima del código](capturas/dia-2-solo-lectura.png)

No es una comprobación de FalOS: la hace el procesador, en cada acceso, sin
coste. Es lo mismo que hacen Windows y Linux.

**Lo que costó.** El dato de dónde está esa lista llega en un registro, y el
arranque lo pisaba antes de mirarlo: Fal ha tenido que aprender a guardarlo.
La pantalla roja de los errores ponía "p?gina": no sabía escribir tildes.
Y para que el procesador haga cumplir el "solo lectura" al propio núcleo hay
que encenderle un bit aparte; sin él, el núcleo se lo salta.

## Día 1: arrancar, escribir en la pantalla, leer el teclado y dormir

![FalOS al arrancar](capturas/dia-1.png)

**Lo que hay.** FalOS arranca en un ordenador virtual, pasa al modo de 64
bits y escribe en la pantalla. Con colores, con tildes, con ñ, con ¿ y ¡, y
sin reventar cuando llega abajo: todo sube una fila, como en una terminal.

Lee el teclado español entero, con mayúsculas, bloqueo de mayúsculas, la ñ,
la ç y la tecla de la tilde: ´ y después a da á. Y lo que escribes hace algo:

![Las órdenes de FalOS](capturas/dia-1-ordenes.png)

- `ayuda`: lo que sabe hacer.
- `limpia`: deja la pantalla en blanco.
- `hora`: la hora del reloj del ordenador.
- `colores`: los 16 colores de la pantalla.
- `encendido`: cuánto lleva encendido.
- `reinicia`: vuelve a arrancar.

**Lo que se aprende.** En modo texto la pantalla no es un aparato al que se
le piden cosas: es memoria. Desde la dirección `0xB8000` hay 80 por 25
casillas de dos bytes, la letra y su color. Lo que se escribe ahí sale en el
monitor. El cursor que parpadea, en cambio, no es una casilla: lo dibuja la
tarjeta, y se le dice dónde ponerlo por dos puertos.

El teclado tampoco manda letras. Manda el número de la tecla que se ha
movido, uno al pulsarla y otro al soltarla. Qué letra es cada tecla lo decide
el sistema: la tecla que en un teclado inglés es el punto y coma, en el
español es la ñ, y es el mismo número.

La hora sale de un chip que lleva un reloj con pila desde los años ochenta.
Guarda cada número en BCD: el 59 no se guarda como 59 sino como `0x59`, una
cifra en cada mitad del byte.

**Lo que costó.** Las tildes, dos veces. Fal guarda los textos en UTF-8,
donde una "á" ocupa dos bytes, y la pantalla habla la página de códigos 437
de IBM, de 1981, donde ocupa uno. Hay que traducir letra a letra, y la 437
no tiene mayúsculas con tilde salvo la É. Y en el teclado la tilde no es una
letra: es una tecla que no escribe nada y cambia la siguiente.

**Y luego, a dormir.** La primera versión esperaba las teclas preguntando sin
parar si había llegado alguna, y eso tenía un núcleo del procesador al 99 %
sin hacer nada. Ahora el teclado avisa él: una interrupción. FalOS duerme, y
cuando pulsas una tecla el procesador lo despierta, apunta la tecla y vuelve
a dormir. Lo mismo el reloj, cien veces por segundo, que es de donde sale
`encendido`.

Medido con QEMU parado 8 segundos sin tocar nada: **del 99 % al 2 %** de un
núcleo.

Para esto Fal ha tenido que aprender a atender interrupciones: una función
normal de Fal se pone a atender una, y el compilador le añade lo que guarda y
devuelve los registros para que el programa interrumpido no note nada.

**Lo que costó.** Al encender, el controlador de interrupciones manda las de
los aparatos a los números 8 a 15, que son los mismos que usa el procesador
para sus propias excepciones. Si activas las interrupciones sin moverlas, el
primer tic del reloj parece un "fallo doble" del procesador. Hay que
remapearlo antes, a partir del 32. Y otra trampa: entre mirar si hay teclas
y dormirse, puede llegar una justo en medio, y entonces el sistema se queda
dormido con una tecla esperando. Se evita cerrando las interrupciones antes
de mirar y abriéndolas en la misma instrucción que duerme.

**Y AltGr.** Con AltGr salen @, #, |, \, [, ], { y } (y ~ y ¬).

![AltGr en FalOS](capturas/dia-1-altgr.png)

Lo curioso es que AltGr no es una tecla nueva: es el Alt de la derecha, y el
teclado lo distingue del de la izquierda mandando antes un byte de aviso,
`0xE0`, que dice "lo siguiente es de las teclas que se añadieron después".
Las flechas y media teclado numérico llegan igual, y antes FalOS no conocía
ese aviso: leía solo el segundo byte. La / del teclado numérico salía como un
guion, porque comparte número con la tecla del guion. Ahora sale la /, y el
Intro del teclado numérico ejecuta la orden como el otro.

El € no sale: la página de códigos 437 es de antes del euro.
