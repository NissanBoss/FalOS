from circuito54 import Autoridad, lista_de
from repetidor53 import Ordenador, disco_con, lista_de_verdad
from torres56 import tres_que_votan

TRES = "Tu circuito de Tor, con tres repetidores"
Ordenador.BIEN = TRES, "Elegidos de 3."

extranas = [Autoridad("extrana%d" % i) for i in range(4)]
with tres_que_votan() as red:
    suyas = [tor.autoridad for tor in red]
    with lista_de_verdad():
        disco_con(red[0].en_mi_lista(), "red54_a.img", lista_de(suyas))
        disco_con(red[1].en_mi_lista(), "red54_b.img", lista_de(suyas + extranas))
    buena, desconfiada = Ordenador("red54_a"), Ordenador("red54_b")
    for ordenador in (buena, desconfiada):
        ordenador.arranca()
    buena.llama(1, TRES)
    desconfiada.llama(1, "a ese mapa le faltan firmas.")
    buena.llama(2, "Elegidos de 3. El mapa lo firman 3 de 3 autoridades.")
    for ordenador in (buena, desconfiada):
        ordenador.fuera()
print("todo bien")
