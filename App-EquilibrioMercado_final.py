import random
import re
import tkinter as tk
from tkinter import messagebox, ttk

# Variables globales para la escala del gráfico (antes 140:100)
MAX_CANTIDAD = 300.0
MAX_PRECIO = 250.0
PASO_CUADRICULA = 20

# Límites de posición para Demanda, Oferta y Precio
MIN_DEMANDA = 0.0 #DEFAULT: 60.0
MAX_DEMANDA = MAX_CANTIDAD
MIN_OFERTA = -MAX_CANTIDAD #DEFAULT: -20.0
MAX_OFERTA = MAX_CANTIDAD #DEFAULT: 60.0
MIN_PRECIO = 0.0 #DEFAULT: 10.0
MAX_PRECIO_SLIDER = MAX_PRECIO


class SimuladorEconomiaApp:

  def __init__(self, root):
    self.root = root
    self.root.title("Simulador Económico General: Oferta, Demanda y Equilibrio")
    self.root.configure(bg="#eef2f6")

    # 1. DETECCIÓN AUTOMÁTICA DE RESOLUCIÓN (Optimizado para 1366x768 y superiores)
    screen_w = self.root.winfo_screenwidth()
    screen_h = self.root.winfo_screenheight()
    win_w = min(1320, int(screen_w * 0.94))
    win_h = min(760, int(screen_h * 0.88))
    pos_x = max(0, (screen_w - win_w) // 2)
    pos_y = max(0, (screen_h - win_h) // 2 - 15)

    self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
    self.root.minsize(920, 580)
    self.compacto = screen_h <= 800

    # Escenarios generales disponibles
    self.escenarios = {
        "Mercado General (Bien Estándar)": {
            "unidad": "unidades",
            "demanda_desc": "Preferencias, ingresos o población",
            "oferta_desc": "Costos de producción, tecnología o clima",
        },
        "Café en Grano (Alimentos)": {
            "unidad": "sacos",
            "demanda_desc": "Moda por cafeterías o invierno (+ consumo)",
            "oferta_desc": "Cosecha abundante o sequía en cultivos",
        },
        "Mascarillas (Crisis Sanitaria)": {
            "unidad": "cajas",
            "demanda_desc": "Alerta sanitaria o miedo al contagio",
            "oferta_desc": "Fábricas nuevas produciendo insumos",
        },
        "Viajes en App (Transporte)": {
            "unidad": "viajes",
            "demanda_desc": "Lluvia o salida de un concierto",
            "oferta_desc": "Conductores conectados o precio gasolina",
        },
    }
    self.escenario_actual = tk.StringVar(
        value="Mercado General (Bien Estándar)"
    )

    # Variables del modelo económico
    self.demanda_base = tk.DoubleVar(value=100.0)
    self.oferta_base = tk.DoubleVar(value=20.0)
    self.precio_actual = tk.DoubleVar(value=40.0)
    self.pendiente = 1.0

    # Estado para arrastre directo sobre el canvas y control de sincronización
    self._sincronizando_entrada = False
    self._elemento_arrastrado = None
    self._ultimo_x_arrastre = None
    self._ultimo_y_arrastre = None
    self._plot_geom = None

    # Preguntas generales de economía con retroalimentación específica por error
    self.preguntas = [
        {
            "tema": "Desplazamiento de la Demanda",
            "pregunta": (
                "1. Si aumenta el ingreso de los consumidores o un producto se"
                " pone de moda (sin cambiar su precio inicial), ¿qué ocurre?"
            ),
            "opciones": [
                "Aumenta la Cantidad Demandada (movimiento sobre la curva).",
                "Aumenta la Demanda (toda la curva se desplaza a la derecha).",
                "La curva de Oferta se desplaza hacia la izquierda.",
            ],
            "correcta": 1,
            "retro_ok": (
                "¡Excelente! Al cambiar un factor distinto al precio (ingresos o"
                " gustos), los consumidores compran más a CUALQUIER precio,"
                " desplazando toda la curva."
            ),
            "retro_error": [
                (
                    "Confundiste 'Demanda' con 'Cantidad Demandada'. Solo nos"
                    " movemos sobre la misma curva cuando cambia el PRECIO del"
                    " propio producto."
                ),
                "",
                (
                    "Los gustos o ingresos afectan a los compradores (Demanda),"
                    " no a los costos de los productores (Oferta)."
                ),
            ],
        },
        {
            "tema": "Ley de la Demanda (Precio vs. Cantidad)",
            "pregunta": (
                "2. Cuando el precio de un producto sube significativamente y"
                " los consumidores compran menos, ¿cómo se denomina este"
                " fenómeno?"
            ),
            "opciones": [
                "Disminución de la Demanda (desplazamiento a la izquierda).",
                "Disminución de la Cantidad Demandada (movimiento sobre la curva).",
                "Exceso de demanda o escasez.",
            ],
            "correcta": 1,
            "retro_ok": (
                "¡Exacto! La Ley de la Demanda indica que si el precio sube, la"
                " CANTIDAD demandada baja, deslizándose el punto sobre la misma"
                " recta."
            ),
            "retro_error": [
                (
                    "Error común: el precio NO desplaza la curva de demanda;"
                    " únicamente provoca un movimiento de un punto a otro sobre"
                    " la misma curva."
                ),
                "",
                (
                    "Un precio alto reduce las ganas de comprar, por lo que no"
                    " genera escasez sino excedente."
                ),
            ],
        },
        {
            "tema": "Desequilibrio: Escasez",
            "pregunta": (
                "3. Si el precio en el mercado se fija POR DEBAJO del punto de"
                " equilibrio, ¿qué ocurrirá?"
            ),
            "opciones": [
                "Excedente: sobrará mercancía sin vender.",
                "El mercado se mantiene en equilibrio automático.",
                "Escasez: la cantidad demandada superará a la cantidad ofertada.",
            ],
            "correcta": 2,
            "retro_ok": (
                "¡Muy bien! Un precio bajo atrae a muchos compradores (Qd alta)"
                " pero desanima a los productores (Qs baja), creando escasez."
            ),
            "retro_error": [
                (
                    "Al revés: los excedentes ocurren cuando el precio es"
                    " demasiado ALTO, no cuando es bajo."
                ),
                (
                    "Solo hay equilibrio cuando el precio coincide con el cruce"
                    " de ambas curvas."
                ),
                "",
            ],
        },
        {
            "tema": "Desplazamiento de la Oferta",
            "pregunta": (
                "4. Una nueva tecnología reduce los costos de producción de las"
                " empresas. ¿Cómo afecta esto al gráfico?"
            ),
            "opciones": [
                "La curva de Oferta se desplaza a la derecha (aumenta la oferta).",
                "Aumenta la Cantidad Ofertada sin mover la curva verde.",
                "La curva de Demanda se desplaza hacia arriba.",
            ],
            "correcta": 0,
            "retro_ok": (
                "¡Correcto! Producir más barato permite ofrecer mayor cantidad"
                " a cada nivel de precio, desplazando toda la curva de oferta."
            ),
            "retro_error": [
                "",
                (
                    "Los costos de producción son un factor externo al precio;"
                    " por lo tanto, trasladan toda la curva de oferta."
                ),
                (
                    "La tecnología de producción reduce costos de las empresas"
                    " (Oferta), no cambia directamente los deseos del comprador."
                ),
            ],
        },
        {
            "tema": "Equilibrio de Mercado",
            "pregunta": (
                "5. ¿Qué condición define al Punto de Equilibrio en cualquier"
                " mercado libre?"
            ),
            "opciones": [
                "Los productores obtienen la máxima ganancia posible.",
                "La Cantidad Demandada es exactamente igual a la Cantidad Ofertada.",
                "El precio del producto es igual a cero.",
            ],
            "correcta": 1,
            "retro_ok": (
                "¡Perfecto! En el punto de equilibrio se vacía el mercado: todo"
                " lo que los vendedores ofrecen a ese precio es adquirido por"
                " los compradores."
            ),
            "retro_error": [
                (
                    "El equilibrio no maximiza el precio, sino que iguala los"
                    " planes de compra y venta."
                ),
                "",
                (
                    "Si el precio fuera cero, habría una demanda enorme y"
                    " prácticamente nadie querría producir."
                ),
            ],
        },
    ]

    # Banco ampliado: 30 preguntas en total, con retroalimentación.
    self.preguntas.extend([
        {
            "tema": "Ley de la demanda",
            "pregunta": (
                "Si el precio de las entradas de cine baja y todo lo demás se"
                " mantiene, ¿qué ocurre?"
            ),
            "opciones": [
                "Aumenta la cantidad demandada.",
                "La demanda se desplaza a la izquierda.",
                "Disminuye la oferta.",
            ],
            "correcta": 0,
            "retro_ok": (
                "Una baja del precio aumenta la cantidad demandada; es un"
                " movimiento sobre la curva de demanda."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Una baja del precio aumenta la cantidad"
                    " demandada; es un movimiento sobre la curva de demanda."
                ),
                (
                    "Revisa el concepto: Una baja del precio aumenta la cantidad"
                    " demandada; es un movimiento sobre la curva de demanda."
                ),
            ],
        },
        {
            "tema": "Ley de la oferta",
            "pregunta": (
                "Si sube el precio del pan, manteniéndose los costos, ¿cómo"
                " suelen responder los productores?"
            ),
            "opciones": [
                "Disminuye la oferta completa.",
                "Aumenta la cantidad ofertada.",
                "La demanda se desplaza a la derecha.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Un precio más alto incentiva una mayor cantidad ofertada, sin"
                " desplazar la curva de oferta."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Un precio más alto incentiva una mayor"
                    " cantidad ofertada, sin desplazar la curva de oferta."
                ),
                "",
                (
                    "Revisa el concepto: Un precio más alto incentiva una mayor"
                    " cantidad ofertada, sin desplazar la curva de oferta."
                ),
            ],
        },
        {
            "tema": "Bienes sustitutos",
            "pregunta": (
                "Si aumenta el precio del té y el café es un sustituto cercano,"
                " ¿qué puede pasar con la demanda de café?"
            ),
            "opciones": ["Disminuye.", "No puede cambiar.", "Aumenta."],
            "correcta": 2,
            "retro_ok": (
                "Al encarecerse un sustituto, algunos consumidores pasan a"
                " comprar café y su demanda aumenta."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Al encarecerse un sustituto, algunos"
                    " consumidores pasan a comprar café y su demanda aumenta."
                ),
                (
                    "Revisa el concepto: Al encarecerse un sustituto, algunos"
                    " consumidores pasan a comprar café y su demanda aumenta."
                ),
                "",
            ],
        },
        {
            "tema": "Bienes complementarios",
            "pregunta": (
                "Si sube mucho el precio de las impresoras, ¿qué puede suceder"
                " con la demanda de tinta compatible?"
            ),
            "opciones": [
                "Disminuye.",
                "Aumenta necesariamente.",
                "Solo cambia la cantidad ofertada de tinta.",
            ],
            "correcta": 0,
            "retro_ok": (
                "Impresoras y tinta son complementarios: si se compran menos"
                " impresoras, puede caer la demanda de tinta."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Impresoras y tinta son"
                    " complementarios: si se compran menos impresoras, puede"
                    " caer la demanda de tinta."
                ),
                (
                    "Revisa el concepto: Impresoras y tinta son"
                    " complementarios: si se compran menos impresoras, puede"
                    " caer la demanda de tinta."
                ),
            ],
        },
        {
            "tema": "Costos de producción",
            "pregunta": (
                "Una sequía eleva el costo de producir verduras. ¿Qué ocurre con"
                " su oferta?"
            ),
            "opciones": [
                "Se desplaza a la derecha.",
                "Se desplaza a la izquierda.",
                "Aumenta la cantidad demandada.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Un aumento del costo de producción reduce la oferta a cada"
                " precio y desplaza su curva a la izquierda."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Un aumento del costo de producción"
                    " reduce la oferta a cada precio y desplaza su curva a la"
                    " izquierda."
                ),
                "",
                (
                    "Revisa el concepto: Un aumento del costo de producción"
                    " reduce la oferta a cada precio y desplaza su curva a la"
                    " izquierda."
                ),
            ],
        },
        {
            "tema": "Tecnología y oferta",
            "pregunta": (
                "Una máquina permite fabricar zapatos con menos recursos. ¿Qué"
                " efecto es esperable?"
            ),
            "opciones": [
                "Caída de la demanda.",
                "Movimiento sobre la misma curva de oferta.",
                "Aumento de la oferta.",
            ],
            "correcta": 2,
            "retro_ok": (
                "Una mejora tecnológica reduce costos y permite ofrecer más a"
                " cada precio."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Una mejora tecnológica reduce costos y"
                    " permite ofrecer más a cada precio."
                ),
                (
                    "Revisa el concepto: Una mejora tecnológica reduce costos y"
                    " permite ofrecer más a cada precio."
                ),
                "",
            ],
        },
        {
            "tema": "Expectativas de consumidores",
            "pregunta": (
                "Si las personas esperan que mañana suba mucho el precio de un"
                " producto, ¿qué puede ocurrir hoy?"
            ),
            "opciones": [
                "Aumenta su demanda actual.",
                "Disminuye necesariamente su oferta actual.",
                "Se reduce automáticamente su precio actual.",
            ],
            "correcta": 0,
            "retro_ok": (
                "La expectativa de aumentos futuros puede incentivar compras"
                " anticipadas y elevar la demanda de hoy."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: La expectativa de aumentos futuros"
                    " puede incentivar compras anticipadas y elevar la demanda"
                    " de hoy."
                ),
                (
                    "Revisa el concepto: La expectativa de aumentos futuros"
                    " puede incentivar compras anticipadas y elevar la demanda"
                    " de hoy."
                ),
            ],
        },
        {
            "tema": "Cantidad demandada y demanda",
            "pregunta": (
                "¿Cuál de estos cambios desplaza la curva de demanda de un bien"
                " normal?"
            ),
            "opciones": [
                "Una reducción de su propio precio.",
                "Un aumento del ingreso de los consumidores.",
                "Un alza de su propio precio.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Para un bien normal, un mayor ingreso aumenta la demanda;"
                " cambiar su precio solo mueve el punto sobre la curva."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Para un bien normal, un mayor ingreso"
                    " aumenta la demanda; cambiar su precio solo mueve el punto"
                    " sobre la curva."
                ),
                "",
                (
                    "Revisa el concepto: Para un bien normal, un mayor ingreso"
                    " aumenta la demanda; cambiar su precio solo mueve el punto"
                    " sobre la curva."
                ),
            ],
        },
        {
            "tema": "Equilibrio de mercado",
            "pregunta": (
                "En un mercado competitivo, el precio de equilibrio se ubica"
                " donde..."
            ),
            "opciones": [
                "La cantidad ofertada es cero.",
                "La demanda siempre es máxima.",
                "La cantidad demandada iguala a la ofertada.",
            ],
            "correcta": 2,
            "retro_ok": (
                "En el equilibrio coinciden los planes de compra y venta: Qd ="
                " Qs."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: En el equilibrio coinciden los planes"
                    " de compra y venta: Qd = Qs."
                ),
                (
                    "Revisa el concepto: En el equilibrio coinciden los planes"
                    " de compra y venta: Qd = Qs."
                ),
                "",
            ],
        },
        {
            "tema": "Escasez",
            "pregunta": "Cuando Qd es mayor que Qs al precio vigente, existe...",
            "opciones": ["Escasez.", "Excedente.", "Equilibrio."],
            "correcta": 0,
            "retro_ok": (
                "Si se quiere comprar más de lo que se ofrece, hay escasez."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Si se quiere comprar más de lo que se"
                    " ofrece, hay escasez."
                ),
                (
                    "Revisa el concepto: Si se quiere comprar más de lo que se"
                    " ofrece, hay escasez."
                ),
            ],
        },
        {
            "tema": "Excedente",
            "pregunta": "Cuando Qs es mayor que Qd al precio vigente, existe...",
            "opciones": ["Escasez.", "Excedente.", "Igualdad de cantidades."],
            "correcta": 1,
            "retro_ok": (
                "Si los productores ofrecen más de lo que se compra, queda un"
                " excedente."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Si los productores ofrecen más de lo"
                    " que se compra, queda un excedente."
                ),
                "",
                (
                    "Revisa el concepto: Si los productores ofrecen más de lo"
                    " que se compra, queda un excedente."
                ),
            ],
        },
        {
            "tema": "Ajuste de precios",
            "pregunta": (
                "Si hay excedente en un mercado competitivo, ¿hacia dónde"
                " tendería el precio?"
            ),
            "opciones": [
                "A subir indefinidamente.",
                "A mantenerse por definición.",
                "A bajar.",
            ],
            "correcta": 2,
            "retro_ok": (
                "Un excedente presiona el precio hacia abajo hasta acercarse al"
                " equilibrio, si los precios son flexibles."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Un excedente presiona el precio hacia"
                    " abajo hasta acercarse al equilibrio, si los precios son"
                    " flexibles."
                ),
                (
                    "Revisa el concepto: Un excedente presiona el precio hacia"
                    " abajo hasta acercarse al equilibrio, si los precios son"
                    " flexibles."
                ),
                "",
            ],
        },
        {
            "tema": "Ajuste de precios",
            "pregunta": (
                "Si hay escasez en un mercado competitivo y los precios son"
                " flexibles, ¿qué tendencia aparece?"
            ),
            "opciones": [
                "El precio tiende a subir.",
                "El precio tiende a bajar.",
                "La oferta desaparece.",
            ],
            "correcta": 0,
            "retro_ok": (
                "La escasez genera presión alcista sobre el precio, acercando"
                " Qd y Qs."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: La escasez genera presión alcista"
                    " sobre el precio, acercando Qd y Qs."
                ),
                (
                    "Revisa el concepto: La escasez genera presión alcista"
                    " sobre el precio, acercando Qd y Qs."
                ),
            ],
        },
        {
            "tema": "Desplazamientos simultáneos",
            "pregunta": (
                "Si aumenta la demanda y la oferta no cambia, ¿qué ocurre"
                " normalmente con el precio y la cantidad de equilibrio?"
            ),
            "opciones": [
                "Ambos disminuyen.",
                "Ambos aumentan.",
                "El precio disminuye y la cantidad aumenta.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Con oferta constante, una demanda mayor eleva tanto el precio"
                " como la cantidad de equilibrio."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Con oferta constante, una demanda"
                    " mayor eleva tanto el precio como la cantidad de"
                    " equilibrio."
                ),
                "",
                (
                    "Revisa el concepto: Con oferta constante, una demanda"
                    " mayor eleva tanto el precio como la cantidad de"
                    " equilibrio."
                ),
            ],
        },
        {
            "tema": "Desplazamientos simultáneos",
            "pregunta": (
                "Si aumenta la oferta y la demanda permanece igual, ¿qué ocurre"
                " normalmente?"
            ),
            "opciones": [
                "Suben precio y cantidad.",
                "Sube el precio y baja la cantidad.",
                "Baja el precio y aumenta la cantidad.",
            ],
            "correcta": 2,
            "retro_ok": (
                "Una oferta mayor, con demanda constante, reduce el precio y"
                " eleva la cantidad de equilibrio."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Una oferta mayor, con demanda"
                    " constante, reduce el precio y eleva la cantidad de"
                    " equilibrio."
                ),
                (
                    "Revisa el concepto: Una oferta mayor, con demanda"
                    " constante, reduce el precio y eleva la cantidad de"
                    " equilibrio."
                ),
                "",
            ],
        },
        {
            "tema": "Desplazamiento de la demanda",
            "pregunta": (
                "Una campaña publicitaria muy efectiva aumenta las preferencias"
                " por un producto. ¿Qué se desplaza?"
            ),
            "opciones": [
                "La demanda hacia la derecha.",
                "La oferta hacia la izquierda.",
                "Solo la cantidad ofertada.",
            ],
            "correcta": 0,
            "retro_ok": (
                "Al cambiar los gustos, aumenta la demanda a cada precio y se"
                " desplaza toda su curva."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Al cambiar los gustos, aumenta la"
                    " demanda a cada precio y se desplaza toda su curva."
                ),
                (
                    "Revisa el concepto: Al cambiar los gustos, aumenta la"
                    " demanda a cada precio y se desplaza toda su curva."
                ),
            ],
        },
        {
            "tema": "Oferta y clima",
            "pregunta": (
                "Una cosecha excepcionalmente buena incrementa la producción de"
                " trigo. ¿Qué efecto es más probable?"
            ),
            "opciones": [
                "Disminución de la demanda.",
                "Aumento de la oferta.",
                "Alza necesaria del precio.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Una cosecha abundante incrementa la cantidad disponible a cada"
                " precio: aumenta la oferta."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Una cosecha abundante incrementa la"
                    " cantidad disponible a cada precio: aumenta la oferta."
                ),
                "",
                (
                    "Revisa el concepto: Una cosecha abundante incrementa la"
                    " cantidad disponible a cada precio: aumenta la oferta."
                ),
            ],
        },
        {
            "tema": "Precio máximo",
            "pregunta": (
                "Un precio máximo obligatorio fijado por debajo del equilibrio"
                " suele producir..."
            ),
            "opciones": ["Un excedente.", "Ningún efecto.", "Escasez."],
            "correcta": 2,
            "retro_ok": (
                "Un techo de precio bajo el equilibrio hace que Qd supere a Qs y"
                " genera escasez."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Un techo de precio bajo el equilibrio"
                    " hace que Qd supere a Qs y genera escasez."
                ),
                (
                    "Revisa el concepto: Un techo de precio bajo el equilibrio"
                    " hace que Qd supere a Qs y genera escasez."
                ),
                "",
            ],
        },
        {
            "tema": "Precio mínimo",
            "pregunta": (
                "Un precio mínimo obligatorio fijado por encima del equilibrio"
                " suele producir..."
            ),
            "opciones": [
                "Excedente.",
                "Escasez.",
                "Una igualdad automática de Qd y Qs.",
            ],
            "correcta": 0,
            "retro_ok": (
                "Un piso de precio sobre el equilibrio provoca Qs mayor que Qd y"
                " genera excedente."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Un piso de precio sobre el equilibrio"
                    " provoca Qs mayor que Qd y genera excedente."
                ),
                (
                    "Revisa el concepto: Un piso de precio sobre el equilibrio"
                    " provoca Qs mayor que Qd y genera excedente."
                ),
            ],
        },
        {
            "tema": "Mercados y población",
            "pregunta": (
                "Si aumenta la población que consume un bien, sin otros cambios,"
                " ¿qué suele ocurrir?"
            ),
            "opciones": [
                "Disminuye la cantidad ofertada.",
                "Aumenta la demanda.",
                "Disminuye la demanda.",
            ],
            "correcta": 1,
            "retro_ok": (
                "Más compradores potenciales pueden aumentar la demanda total del"
                " mercado."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: Más compradores potenciales pueden"
                    " aumentar la demanda total del mercado."
                ),
                "",
                (
                    "Revisa el concepto: Más compradores potenciales pueden"
                    " aumentar la demanda total del mercado."
                ),
            ],
        },
        {
            "tema": "Lectura del gráfico",
            "pregunta": (
                "En el gráfico tradicional con precio en el eje vertical, ¿qué"
                " pendiente tiene la curva de demanda?"
            ),
            "opciones": [
                "Positiva.",
                "Horizontal en todos los casos.",
                "Negativa.",
            ],
            "correcta": 2,
            "retro_ok": (
                "La curva de demanda habitual es descendente: a precios más"
                " altos se demanda menos cantidad."
            ),
            "retro_error": [
                (
                    "Revisa el concepto: La curva de demanda habitual es"
                    " descendente: a precios más altos se demanda menos"
                    " cantidad."
                ),
                (
                    "Revisa el concepto: La curva de demanda habitual es"
                    " descendente: a precios más altos se demanda menos"
                    " cantidad."
                ),
                "",
            ],
        },
        {
            "tema": "Lectura del gráfico",
            "pregunta": (
                "En el gráfico tradicional con precio en el eje vertical, ¿qué"
                " pendiente tiene la curva de oferta?"
            ),
            "opciones": ["Positiva.", "Negativa.", "Siempre vertical."],
            "correcta": 0,
            "retro_ok": (
                "La oferta suele ser ascendente: a precios más altos los"
                " productores ofrecen más."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: La oferta suele ser ascendente: a"
                    " precios más altos los productores ofrecen más."
                ),
                (
                    "Revisa el concepto: La oferta suele ser ascendente: a"
                    " precios más altos los productores ofrecen más."
                ),
            ],
        },
        {
            "tema": "Calcular cantidad demandada",
            "pregunta": "Si Qd = 100 - P y el precio es 30, ¿cuánto vale Qd?",
            "opciones": [
                "30 unidades.",
                "70 unidades.",
                "130 unidades.",
            ],
            "correcta": 1,
            "retro_ok": "Sustituyendo P = 30: Qd = 100 - 30 = 70 unidades.",
            "retro_error": [
                (
                    "Revisa el concepto: Sustituyendo P = 30: Qd = 100 - 30 ="
                    " 70 unidades."
                ),
                "",
                (
                    "Revisa el concepto: Sustituyendo P = 30: Qd = 100 - 30 ="
                    " 70 unidades."
                ),
            ],
        },
        {
            "tema": "Calcular cantidad ofertada",
            "pregunta": "Si Qs = 20 + P y el precio es 30, ¿cuánto vale Qs?",
            "opciones": [
                "20 unidades.",
                "30 unidades.",
                "50 unidades.",
            ],
            "correcta": 2,
            "retro_ok": "Sustituyendo P = 30: Qs = 20 + 30 = 50 unidades.",
            "retro_error": [
                (
                    "Revisa el concepto: Sustituyendo P = 30: Qs = 20 + 30 ="
                    " 50 unidades."
                ),
                (
                    "Revisa el concepto: Sustituyendo P = 30: Qs = 20 + 30 ="
                    " 50 unidades."
                ),
                "",
            ],
        },
        {
            "tema": "Calcular equilibrio",
            "pregunta": (
                "Si Qd = 100 - P y Qs = 20 + P, ¿cuál es el precio de"
                " equilibrio?"
            ),
            "opciones": ["$40.", "$60.", "$80."],
            "correcta": 0,
            "retro_ok": (
                "Igualando 100 - P = 20 + P, tenemos 80 = 2P, por tanto P = 40."
            ),
            "retro_error": [
                "",
                (
                    "Revisa el concepto: Igualando 100 - P = 20 + P, tenemos 80"
                    " = 2P, por tanto P = 40."
                ),
                (
                    "Revisa el concepto: Igualando 100 - P = 20 + P, tenemos 80"
                    " = 2P, por tanto P = 40."
                ),
            ],
        },
    ])
    # Niveles pedagógicos de las 30 preguntas originales (10 por nivel).
    niveles = (
        ["Intermedia", "Básica", "Básica", "Intermedia", "Básica"]
        + [
            "Básica",
            "Básica",
            "Intermedia",
            "Intermedia",
            "Intermedia",
            "Intermedia",
            "Intermedia",
            "Básica",
            "Básica",
            "Básica",
            "Básica",
            "Intermedia",
            "Avanzada",
            "Avanzada",
            "Intermedia",
            "Intermedia",
            "Avanzada",
            "Avanzada",
            "Avanzada",
            "Básica",
            "Avanzada",
            "Avanzada",
            "Avanzada",
            "Avanzada",
            "Avanzada",
        ]
    )
    for q, nivel in zip(self.preguntas, niveles):
      q["pregunta"] = re.sub(r"^\d+\.\s*", "", q["pregunta"])
      q["dificultad"] = nivel

    self.preguntas.extend(self.generar_preguntas_adicionales())
    self.banco_preguntas = self.preguntas
    self.cantidad_quiz = tk.StringVar(value="10")
    self.dificultad_quiz = tk.StringVar(value="Todas")
    self.preguntas = self.seleccionar_preguntas()

    self.idx_pregunta = 0
    self.puntaje = 0
    self.respondidas = 0
    self.temas_fallados = []
    self.respuesta_seleccionada = tk.IntVar(value=-1)

    self.construir_interfaz()
    self._sincronizar_entradas_desde_variables()
    self.actualizar_grafico(origen="inicio")
    self.cargar_pregunta()
    self.actualizar_evaluacion()

  # =========================================================================
  # ESTRUCTURA GENERAL DE LA VENTANA
  # =========================================================================
  def construir_interfaz(self):
    pad_ext = 8 if self.compacto else 12

    frame_superior = tk.Frame(self.root, bg="#eef2f6")
    frame_superior.pack(
        side="top", fill="both", expand=True, padx=pad_ext, pady=(pad_ext, 4)
    )

    frame_superior.columnconfigure(0, weight=58, uniform="cols")
    frame_superior.columnconfigure(1, weight=42, uniform="cols")
    frame_superior.rowconfigure(0, weight=1)

    # 1. PANEL IZQUIERDO: Simulador + Retroalimentación en vivo
    self.panel_izq = tk.Frame(
        frame_superior,
        bg="white",
        bd=1,
        relief="solid",
        padx=10,
        pady=6 if self.compacto else 10,
    )
    self.panel_izq.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    self.setup_panel_izquierdo(self.panel_izq)

    # 2. PANEL DERECHO: Quiz con Retroalimentación Conceptual
    self.panel_der = tk.Frame(
        frame_superior,
        bg="white",
        bd=1,
        relief="solid",
        padx=12,
        pady=8 if self.compacto else 12,
    )
    self.panel_der.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    self.setup_panel_derecho(self.panel_der)

    # 3. PANEL INFERIOR: Sistema de Evaluación Integral
    self.panel_inf = tk.Frame(
        self.root,
        bg="#0f172a",
        bd=1,
        relief="solid",
        padx=15,
        pady=8 if self.compacto else 12,
    )
    self.panel_inf.pack(side="bottom", fill="x", padx=pad_ext, pady=(4, pad_ext))
    self.setup_panel_inferior(self.panel_inf)

  # =========================================================================
  # PANEL IZQUIERDO: GRÁFICO, ESCENARIOS, SLIDERS Y TUTOR EN VIVO
  # =========================================================================
  def setup_panel_izquierdo(self, parent):
    # Encabezado con selector de escenario general
    header = tk.Frame(parent, bg="white")
    header.pack(fill="x", pady=(0, 4))

    tk.Label(
        header,
        text="📊 Simulador:",
        font=("Segoe UI", 10 if self.compacto else 11, "bold"),
        bg="white",
        fg="#0f172a",
    ).pack(side="left")

    combo = ttk.Combobox(
        header,
        textvariable=self.escenario_actual,
        values=list(self.escenarios.keys()),
        state="readonly",
        width=28,
        font=("Segoe UI", 8 if self.compacto else 9),
    )
    combo.pack(side="left", padx=6)
    combo.bind("<<ComboboxSelected>>", self.cambiar_escenario)

    self.lbl_estado_mercado = tk.Label(
        header,
        text="",
        font=("Segoe UI", 9 if self.compacto else 10, "bold"),
        bg="white",
    )
    self.lbl_estado_mercado.pack(side="right")

    # Canvas del gráfico con soporte de arrastre directo sobre curvas y precio
    canvas_h = 205 if self.compacto else 290
    self.canvas = tk.Canvas(
        parent, bg="#ffffff", height=canvas_h, bd=1, relief="groove"
    )
    self.canvas.pack(fill="both", expand=True, pady=(0, 4))
    self.canvas.bind(
        "<Configure>", lambda e: self.actualizar_grafico(origen="resize")
    )
    self.canvas.bind("<ButtonPress-1>", self._iniciar_arrastre)
    self.canvas.bind("<B1-Motion>", self._mover_arrastre)
    self.canvas.bind("<ButtonRelease-1>", self._soltar_arrastre)

    # Caja de Retroalimentación en Vivo del Simulador (Tutor Automático)
    self.box_tutor = tk.Frame(
        parent,
        bg="#eff6ff",
        bd=1,
        relief="solid",
        padx=8,
        pady=4 if self.compacto else 6,
    )
    self.box_tutor.pack(fill="x", pady=(0, 5))

    self.lbl_tutor_titulo = tk.Label(
        self.box_tutor,
        text="💡 Retroalimentación en tiempo real:",
        font=("Segoe UI", 8 if self.compacto else 9, "bold"),
        bg="#eff6ff",
        fg="#1d4ed8",
    )
    self.lbl_tutor_titulo.pack(anchor="w")

    self.lbl_tutor_texto = tk.Label(
        self.box_tutor,
        text="",
        font=("Segoe UI", 8 if self.compacto else 9),
        bg="#eff6ff",
        fg="#1e3a8a",
        justify="left",
    )
    self.lbl_tutor_texto.pack(anchor="w", fill="x")
    self.box_tutor.bind(
        "<Configure>",
        lambda e: self.lbl_tutor_texto.config(wraplength=max(300, e.width - 20)),
    )

    # Controles deslizantes + cuadros de posición (3 columnas)
    frame_sliders = tk.Frame(parent, bg="white")
    frame_sliders.pack(fill="x")
    frame_sliders.columnconfigure((0, 1, 2), weight=1, uniform="sliders")

    esc = self.escenarios[self.escenario_actual.get()]

    self.lbl_desc_demanda, self.entry_demanda = self.crear_slider(
        frame_sliders,
        col=0,
        titulo="1. Demanda (Curva)",
        desc=esc["demanda_desc"],
        var=self.demanda_base,
        desde=MIN_DEMANDA,
        hasta=MAX_DEMANDA,
        color="#2563eb",
        origen="demanda",
        etiqueta_entrada="Pos:",
    )
    self.lbl_desc_oferta, self.entry_oferta = self.crear_slider(
        frame_sliders,
        col=1,
        titulo="2. Oferta (Curva)",
        desc=esc["oferta_desc"],
        var=self.oferta_base,
        desde=MIN_OFERTA,
        hasta=MAX_OFERTA,
        color="#16a34a",
        origen="oferta",
        etiqueta_entrada="Pos:",
    )
    _, self.entry_precio = self.crear_slider(
        frame_sliders,
        col=2,
        titulo="3. Precio ($)",
        desc="Mueve Qd y Qs sobre curva",
        var=self.precio_actual,
        desde=MIN_PRECIO,
        hasta=MAX_PRECIO_SLIDER,
        color="#dc2626",
        origen="precio",
        etiqueta_entrada="$:",
    )

    # Botones de acción
    frame_btns = tk.Frame(parent, bg="white")
    frame_btns.pack(fill="x", pady=(5, 0))

    tk.Button(
        frame_btns,
        text="⚖️ Fijar Precio de Equilibrio",
        font=("Segoe UI", 8 if self.compacto else 9, "bold"),
        bg="#0f172a",
        fg="white",
        relief="flat",
        padx=10,
        pady=3 if self.compacto else 4,
        cursor="hand2",
        command=self.fijar_equilibrio,
    ).pack(side="left")

    tk.Button(
        frame_btns,
        text="🔄 Reiniciar",
        font=("Segoe UI", 8 if self.compacto else 9),
        bg="#e2e8f0",
        fg="#1e293b",
        relief="flat",
        padx=10,
        pady=3 if self.compacto else 4,
        cursor="hand2",
        command=self.reiniciar_valores,
    ).pack(side="left", padx=8)

    self.lbl_datos_mini = tk.Label(
        frame_btns,
        text="",
        font=("Segoe UI", 8, "bold"),
        bg="white",
        fg="#475569",
    )
    self.lbl_datos_mini.pack(side="right")

  def crear_slider(
      self,
      parent,
      col,
      titulo,
      desc,
      var,
      desde,
      hasta,
      color,
      origen,
      etiqueta_entrada="Pos:",
  ):
    box = tk.Frame(
        parent,
        bg="#f8fafc",
        bd=1,
        relief="groove",
        padx=6,
        pady=3 if self.compacto else 5,
    )
    box.grid(row=0, column=col, sticky="ew", padx=2)

    fila_top = tk.Frame(box, bg="#f8fafc")
    fila_top.pack(fill="x")

    tk.Label(
        fila_top,
        text=titulo,
        font=("Segoe UI", 8 if self.compacto else 9, "bold"),
        bg="#f8fafc",
        fg=color,
    ).pack(side="left")

    tk.Label(
        fila_top,
        text=etiqueta_entrada,
        font=("Segoe UI", 7, "bold"),
        bg="#f8fafc",
        fg="#475569",
    ).pack(side="left", padx=(6, 2))
    entrada = tk.Entry(
        fila_top,
        width=6,
        font=("Segoe UI", 8),
        bg="white",
        fg="#0f172a",
        relief="solid",
        bd=1,
        justify="right",
    )
    entrada.pack(side="left")
    entrada.bind(
        "<KeyRelease>",
        lambda e, ent=entrada, v=var, lo=desde, hi=hasta, org=origen: (
            self._aplicar_entrada_valor(
                ent, v, lo, hi, org, estricto=False
            )
        ),
    )
    entrada.bind(
        "<Return>",
        lambda e, ent=entrada, v=var, lo=desde, hi=hasta, org=origen: (
            self._aplicar_entrada_valor(
                ent, v, lo, hi, org, estricto=True
            )
        ),
    )
    entrada.bind(
        "<FocusOut>",
        lambda e, ent=entrada, v=var, lo=desde, hi=hasta, org=origen: (
            self._aplicar_entrada_valor(
                ent, v, lo, hi, org, estricto=True
            )
        ),
    )

    lbl_sub = tk.Label(
        box, text=desc, font=("Segoe UI", 7), bg="#f8fafc", fg="#64748b"
    )
    lbl_sub.pack(anchor="w")

    tk.Scale(
        box,
        from_=desde,
        to=hasta,
        orient="horizontal",
        variable=var,
        bg="#f8fafc",
        highlightthickness=0,
        troughcolor="#cbd5e1",
        activebackground=color,
        sliderlength=18 if self.compacto else 24,
        width=10 if self.compacto else 14,
        command=lambda v, org=origen: self._al_mover_slider(org),
    ).pack(fill="x")

    return lbl_sub, entrada

  def _al_mover_slider(self, origen):
    self._sincronizar_entradas_desde_variables()
    self.actualizar_grafico(origen=origen)

  def _sincronizar_entradas_desde_variables(self):
    if self._sincronizando_entrada:
      return
    self._sincronizando_entrada = True
    try:
      pares = [
          ("entry_demanda", self.demanda_base),
          ("entry_oferta", self.oferta_base),
          ("entry_precio", self.precio_actual),
      ]
      for attr, var in pares:
        entrada = getattr(self, attr, None)
        if entrada and self.root.focus_get() != entrada:
          entrada.delete(0, tk.END)
          entrada.insert(0, f"{var.get():.1f}")
    finally:
      self._sincronizando_entrada = False

  def _aplicar_entrada_valor(
      self, entrada, var, min_val, max_val, origen, estricto=False
  ):
    if self._sincronizando_entrada:
      return
    texto = entrada.get().strip().replace(",", ".")
    if not texto or texto in ("-", "+", ".", "-."):
      if estricto:
        self._sincronizar_entradas_desde_variables()
      return
    try:
      valor = float(texto)
    except ValueError:
      if estricto:
        self._sincronizar_entradas_desde_variables()
      return

    if estricto:
      valor_ajustado = max(min_val, min(max_val, valor))
      self._sincronizando_entrada = True
      try:
        entrada.delete(0, tk.END)
        entrada.insert(0, f"{valor_ajustado:.1f}")
      finally:
        self._sincronizando_entrada = False
      var.set(round(valor_ajustado, 1))
      self.actualizar_grafico(origen=origen)
    elif min_val <= valor <= max_val:
      var.set(round(valor, 1))
      self.actualizar_grafico(origen=origen)

  def _iniciar_arrastre(self, event):
    if not self._plot_geom:
      return
    geom = self._plot_geom
    plot_w = geom["plot_w"]
    plot_h = geom["plot_h"]
    max_q = geom["max_q"]
    max_p = geom["max_p"]

    p_clic = ((geom["margin_t"] + plot_h - event.y) / plot_h) * max_p
    q_clic = ((event.x - geom["margin_l"]) / plot_w) * max_q

    # 1. Revisar si el clic está cerca de la línea horizontal de Precio Actual
    dist_p = abs(p_clic - self.precio_actual.get())
    if dist_p <= max_p * 0.035:
      self._elemento_arrastrado = "precio"
      self._ultimo_y_arrastre = event.y
      return

    # 2. Revisar cercanía a curvas de Demanda u Oferta
    qd_en_p = max(0.0, self.demanda_base.get() - self.pendiente * p_clic)
    qs_en_p = max(0.0, self.oferta_base.get() + self.pendiente * p_clic)

    dist_d = abs(q_clic - qd_en_p)
    dist_s = abs(q_clic - qs_en_p)
    umbral_q = max_q * 0.06

    if dist_d <= umbral_q and dist_d <= dist_s:
      self._elemento_arrastrado = "demanda"
      self._ultimo_x_arrastre = event.x
    elif dist_s <= umbral_q:
      self._elemento_arrastrado = "oferta"
      self._ultimo_x_arrastre = event.x
    else:
      self._elemento_arrastrado = None

  def _mover_arrastre(self, event):
    if not self._elemento_arrastrado or not self._plot_geom:
      return
    geom = self._plot_geom

    if self._elemento_arrastrado == "precio":
      delta_py = self._ultimo_y_arrastre - event.y
      self._ultimo_y_arrastre = event.y
      delta_p = (delta_py / geom["plot_h"]) * geom["max_p"]
      nuevo_p = max(
          MIN_PRECIO, min(MAX_PRECIO_SLIDER, self.precio_actual.get() + delta_p)
      )
      self.precio_actual.set(round(nuevo_p, 1))
      self._sincronizar_entradas_desde_variables()
      self.actualizar_grafico(origen="precio")
      return

    delta_px = event.x - self._ultimo_x_arrastre
    self._ultimo_x_arrastre = event.x
    delta_q = (delta_px / geom["plot_w"]) * geom["max_q"]

    if self._elemento_arrastrado == "demanda":
      nuevo_a = max(
          MIN_DEMANDA, min(MAX_DEMANDA, self.demanda_base.get() + delta_q)
      )
      self.demanda_base.set(round(nuevo_a, 1))
      self._sincronizar_entradas_desde_variables()
      self.actualizar_grafico(origen="demanda")
    elif self._elemento_arrastrado == "oferta":
      nuevo_c = max(
          MIN_OFERTA, min(MAX_OFERTA, self.oferta_base.get() + delta_q)
      )
      self.oferta_base.set(round(nuevo_c, 1))
      self._sincronizar_entradas_desde_variables()
      self.actualizar_grafico(origen="oferta")

  def _soltar_arrastre(self, event):
    self._elemento_arrastrado = None
    self._ultimo_x_arrastre = None
    self._ultimo_y_arrastre = None

  def cambiar_escenario(self, event=None):
    esc = self.escenarios[self.escenario_actual.get()]
    self.lbl_desc_demanda.config(text=esc["demanda_desc"])
    self.lbl_desc_oferta.config(text=esc["oferta_desc"])
    self.actualizar_grafico(origen="escenario")

  # =========================================================================
  # PANEL DERECHO: QUIZ DE COMPROBACIÓN
  # =========================================================================
  def setup_panel_derecho(self, parent):
    tk.Label(
        parent,
        text="📝 Quiz de Comprensión",
        font=("Segoe UI", 11 if self.compacto else 12, "bold"),
        bg="white",
        fg="#0f172a",
    ).pack(anchor="w")
    tk.Label(
        parent,
        text="Comprueba tu respuesta manipulando el gráfico izquierdo.",
        font=("Segoe UI", 8, "italic"),
        bg="white",
        fg="#64748b",
    ).pack(anchor="w", pady=(0, 6))

    ttk.Separator(parent, orient="horizontal").pack(fill="x", pady=(0, 6))

    config = tk.Frame(parent, bg="white")
    config.pack(fill="x", pady=(0, 6))
    tk.Label(config, text="Cantidad:", bg="white", font=("Segoe UI", 8)).pack(
        side="left"
    )
    self.combo_cantidad = ttk.Combobox(
        config,
        textvariable=self.cantidad_quiz,
        values=("5", "10", "20", "30"),
        state="readonly",
        width=4,
    )
    self.combo_cantidad.pack(side="left", padx=(4, 12))
    tk.Label(config, text="Dificultad:", bg="white", font=("Segoe UI", 8)).pack(
        side="left"
    )
    self.combo_dificultad = ttk.Combobox(
        config,
        textvariable=self.dificultad_quiz,
        values=("Todas", "Básica", "Intermedia", "Avanzada"),
        state="readonly",
        width=11,
    )
    self.combo_dificultad.pack(side="left", padx=(4, 0))
    tk.Label(
        parent,
        text="Elige las opciones y luego presiona Iniciar.",
        bg="white",
        fg="#64748b",
        font=("Segoe UI", 8),
    ).pack(anchor="w", pady=(3, 6))
    self.btn_iniciar_quiz = tk.Button(
        parent,
        text="▶ Iniciar cuestionario",
        bg="#2563eb",
        fg="white",
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        pady=7,
        command=self.iniciar_quiz,
    )
    self.btn_iniciar_quiz.pack(fill="x", pady=(0, 10))
    self.area_quiz = tk.Frame(parent, bg="white")
    # La zona de preguntas permanece oculta hasta pulsar Iniciar.
    quiz_parent = self.area_quiz

    self.lbl_progreso_quiz = tk.Label(
        quiz_parent,
        text="",
        font=("Segoe UI", 9, "bold"),
        bg="white",
        fg="#2563eb",
    )
    self.lbl_progreso_quiz.pack(anchor="w")

    self.lbl_pregunta = tk.Label(
        quiz_parent,
        text="",
        font=("Segoe UI", 9 if self.compacto else 10, "bold"),
        bg="white",
        fg="#1e293b",
        justify="left",
    )
    self.lbl_pregunta.pack(anchor="w", fill="x", pady=(6, 8))

    self.radios = []
    for i in range(3):
      rb = tk.Radiobutton(
          quiz_parent,
          text="",
          variable=self.respuesta_seleccionada,
          value=i,
          font=("Segoe UI", 8 if self.compacto else 9),
          bg="#f8fafc",
          fg="#0f172a",
          activebackground="#e2e8f0",
          justify="left",
          anchor="w",
          padx=6,
          pady=4 if self.compacto else 6,
          bd=1,
          relief="groove",
          cursor="hand2",
      )
      rb.pack(fill="x", pady=3)
      self.radios.append(rb)

    # Caja de retroalimentación inmediata de la pregunta
    self.frame_fb = tk.Frame(quiz_parent, bg="white")
    self.frame_fb.pack(fill="x", pady=(6, 4))

    self.lbl_feedback = tk.Label(
        self.frame_fb,
        text="",
        font=("Segoe UI", 8 if self.compacto else 9),
        bg="white",
        justify="left",
    )
    self.lbl_feedback.pack(anchor="w", fill="x")

    quiz_parent.bind("<Configure>", self.ajustar_textos_quiz)

    frame_q_btns = tk.Frame(quiz_parent, bg="white")
    frame_q_btns.pack(side="bottom", fill="x", pady=(4, 0))

    self.btn_verificar = tk.Button(
        frame_q_btns,
        text="✔ Verificar",
        font=("Segoe UI", 8 if self.compacto else 9, "bold"),
        bg="#2563eb",
        fg="white",
        relief="flat",
        padx=12,
        pady=5,
        cursor="hand2",
        command=self.verificar_respuesta,
    )
    self.btn_verificar.pack(side="left")

    self.btn_siguiente = tk.Button(
        frame_q_btns,
        text="Siguiente ➔",
        font=("Segoe UI", 8 if self.compacto else 9, "bold"),
        bg="#0f172a",
        fg="white",
        relief="flat",
        padx=12,
        pady=5,
        cursor="hand2",
        command=self.siguiente_pregunta,
        state="disabled",
    )
    self.btn_siguiente.pack(side="left", padx=6)

    self.btn_reiniciar_quiz = tk.Button(
        frame_q_btns,
        text="Nueva ronda",
        font=("Segoe UI", 8),
        bg="#e2e8f0",
        fg="#334155",
        relief="flat",
        padx=8,
        pady=5,
        cursor="hand2",
        command=self.volver_a_configuracion,
    )
    self.btn_reiniciar_quiz.pack(side="right")

  def ajustar_textos_quiz(self, event):
    ancho_disponible = max(250, event.width - 35)
    self.lbl_pregunta.config(wraplength=ancho_disponible)
    self.lbl_feedback.config(wraplength=ancho_disponible)
    for rb in self.radios:
      rb.config(wraplength=ancho_disponible - 25)

  # =========================================================================
  # PANEL INFERIOR: SISTEMA DE EVALUACIÓN Y RETROALIMENTACIÓN FINAL
  # =========================================================================
  def setup_panel_inferior(self, parent):
    col_izq = tk.Frame(parent, bg="#0f172a")
    col_izq.pack(side="left", fill="y", padx=(0, 18))

    tk.Label(
        col_izq,
        text="🎓 EVALUACIÓN DE APRENDIZAJE",
        font=("Segoe UI", 9 if self.compacto else 10, "bold"),
        bg="#0f172a",
        fg="#38bdf8",
    ).pack(anchor="w")

    self.lbl_score_detalle = tk.Label(
        col_izq,
        text="Aciertos: 0 / 30  |  Dominio: 0%",
        font=("Segoe UI", 10 if self.compacto else 11, "bold"),
        bg="#0f172a",
        fg="white",
    )
    self.lbl_score_detalle.pack(anchor="w", pady=(2, 4))

    style = ttk.Style()
    style.theme_use("clam")
    style.configure(
        "Eval.Horizontal.TProgressbar",
        troughcolor="#1e293b",
        background="#22c55e",
        thickness=12 if self.compacto else 14,
    )
    self.barra_progreso = ttk.Progressbar(
        col_izq,
        style="Eval.Horizontal.TProgressbar",
        orient="horizontal",
        length=240 if self.compacto else 280,
        mode="determinate",
        maximum=100,
    )
    self.barra_progreso.pack(anchor="w")

    col_der = tk.Frame(
        parent, bg="#1e293b", padx=12, pady=6 if self.compacto else 8
    )
    col_der.pack(side="left", fill="both", expand=True)

    self.lbl_veredicto = tk.Label(
        col_der,
        text="ESTADO: EN EVALUACIÓN",
        font=("Segoe UI", 10 if self.compacto else 11, "bold"),
        bg="#1e293b",
        fg="#facc15",
    )
    self.lbl_veredicto.pack(anchor="w")

    self.lbl_diagnostico = tk.Label(
        col_der,
        text="",
        font=("Segoe UI", 8 if self.compacto else 9),
        bg="#1e293b",
        fg="#e2e8f0",
        justify="left",
    )
    self.lbl_diagnostico.pack(anchor="w", fill="x", pady=(2, 0))

    col_der.bind(
        "<Configure>",
        lambda e: self.lbl_diagnostico.config(
            wraplength=max(300, e.width - 30)
        ),
    )

  # =========================================================================
  # LÓGICA DEL SIMULADOR Y RETROALIMENTACIÓN EN VIVO
  # =========================================================================
  def calcular_valores(self):
    A = self.demanda_base.get()
    C = self.oferta_base.get()
    P = self.precio_actual.get()
    b = self.pendiente

    qd = max(0, A - b * P)
    qs = max(0, C + b * P)
    p_eq = (A - C) / (2 * b)
    q_eq = A - b * p_eq

    return A, C, P, qd, qs, p_eq, q_eq

  def fijar_equilibrio(self):
    _, _, _, _, _, p_eq, _ = self.calcular_valores()
    self.precio_actual.set(round(p_eq, 1))
    self._sincronizar_entradas_desde_variables()
    self.actualizar_grafico(origen="equilibrio")

  def reiniciar_valores(self):
    self.demanda_base.set(100.0)
    self.oferta_base.set(20.0)
    self.precio_actual.set(40.0)
    self._sincronizar_entradas_desde_variables()
    self.actualizar_grafico(origen="inicio")

  def generar_retroalimentacion_tutor(self, origen, P, qd, qs, p_eq, q_eq):
    unidad = self.escenarios[self.escenario_actual.get()]["unidad"]
    diff = qd - qs

    if abs(diff) <= 1.5:
      situacion = (
          f"El mercado está en EQUILIBRIO (Qd = Qs = {q_eq:.0f} {unidad} a"
          f" ${p_eq:.1f}). No sobra ni falta producto."
      )
    elif diff > 0:
      situacion = (
          f"Hay ESCASEZ de {diff:.0f} {unidad} (piden {qd:.0f}, pero solo"
          f" ofrecen {qs:.0f}). El precio (${P:.1f}) está bajo; tenderá a subir"
          f" hacia ${p_eq:.1f}."
      )
    else:
      situacion = (
          f"Hay EXCEDENTE de {abs(diff):.0f} {unidad} (ofrecen {qs:.0f}, pero"
          f" solo compran {qd:.0f}). El precio (${P:.1f}) es alto; tenderá a"
          f" bajar hacia ${p_eq:.1f}."
      )

    if origen == "demanda":
      accion = (
          "Desplazaste TODA la curva de Demanda (azul). Esto ocurre por"
          " factores externos al precio, cambiando el punto de equilibrio."
      )
    elif origen == "oferta":
      accion = (
          "Desplazaste TODA la curva de Oferta (verde). Cambiaron las"
          " condiciones de producción, moviendo el equilibrio."
      )
    elif origen == "precio":
      accion = (
          "Cambiaste el PRECIO: las curvas NO se movieron, solo se deslizaron"
          " las cantidades (Qd y Qs) sobre sus mismas rectas."
      )
    elif origen == "equilibrio":
      accion = (
          "Ajustaste el precio exactamente al cruce de las curvas donde oferta"
          " y demanda se igualan."
      )
    else:
      accion = (
          "Mueve los controles 1, 2 y 3 (o escribe su valor / arrastra en el"
          " gráfico) para ver cómo cambian curvas y cantidades."
      )

    self.lbl_tutor_texto.config(text=f"{accion} {situacion}")

  def actualizar_grafico(self, origen="resize"):
    A, C, P, qd, qs, p_eq, q_eq = self.calcular_valores()

    if origen != "resize":
      self.generar_retroalimentacion_tutor(origen, P, qd, qs, p_eq, q_eq)

    self.canvas.delete("all")
    w = self.canvas.winfo_width()
    h = self.canvas.winfo_height()
    if w < 100 or h < 80:
      return

    margin_l, margin_r, margin_t, margin_b = 48, 22, 22, 36
    plot_w = w - margin_l - margin_r
    plot_h = h - margin_t - margin_b
    max_q = MAX_CANTIDAD
    max_p = MAX_PRECIO

    self._plot_geom = {
        "margin_l": margin_l,
        "margin_t": margin_t,
        "plot_w": plot_w,
        "plot_h": plot_h,
        "max_q": max_q,
        "max_p": max_p,
    }

    def to_px(q, p):
      x = margin_l + (q / max_q) * plot_w
      y = margin_t + plot_h - (p / max_p) * plot_h
      return x, y

    # Cuadrícula
    for i in range(0, int(max_q) + 1, PASO_CUADRICULA):
      x, _ = to_px(i, 0)
      self.canvas.create_line(
          x, margin_t, x, margin_t + plot_h, fill="#f1f5f9"
      )
      self.canvas.create_text(
          x,
          margin_t + plot_h + 12,
          text=str(i),
          font=("Segoe UI", 8),
          fill="#64748b",
      )

    for j in range(0, int(max_p) + 1, PASO_CUADRICULA):
      _, y = to_px(0, j)
      self.canvas.create_line(
          margin_l, y, margin_l + plot_w, y, fill="#f1f5f9"
      )
      self.canvas.create_text(
          margin_l - 18,
          y,
          text=f"${j}",
          font=("Segoe UI", 8),
          fill="#64748b",
      )

    # Ejes
    self.canvas.create_line(
        margin_l,
        margin_t,
        margin_l,
        margin_t + plot_h,
        width=2,
        fill="#334155",
    )
    self.canvas.create_line(
        margin_l,
        margin_t + plot_h,
        margin_l + plot_w,
        margin_t + plot_h,
        width=2,
        fill="#334155",
    )
    self.canvas.create_text(
        margin_l,
        margin_t - 10,
        text="Precio ($)",
        font=("Segoe UI", 8, "bold"),
        fill="#1e293b",
    )
    self.canvas.create_text(
        margin_l + plot_w - 22,
        margin_t + plot_h + 24,
        text="Cantidad",
        font=("Segoe UI", 8, "bold"),
        fill="#1e293b",
    )

    b = self.pendiente

    # Curva Demanda
    p1_d, q1_d = 0, min(max_q, A)
    if A > max_q:
      p1_d = (A - max_q) / b
    p2_d = min(max_p, A / b)
    q2_d = max(0, A - b * p2_d)
    x1_d, y1_d = to_px(q1_d, p1_d)
    x2_d, y2_d = to_px(q2_d, p2_d)
    self.canvas.create_line(x1_d, y1_d, x2_d, y2_d, fill="#2563eb", width=3)
    self.canvas.create_text(
        x1_d - 12,
        y1_d - 10,
        text="Demanda",
        fill="#2563eb",
        font=("Segoe UI", 8, "bold"),
    )

    # Curva Oferta
    p1_s = max(0, -C / b)
    q1_s = max(0, C + b * p1_s)
    p2_s = min(max_p, (max_q - C) / b)
    q2_s = min(max_q, C + b * p2_s)
    x1_s, y1_s = to_px(q1_s, p1_s)
    x2_s, y2_s = to_px(q2_s, p2_s)
    self.canvas.create_line(x1_s, y1_s, x2_s, y2_s, fill="#16a34a", width=3)
    self.canvas.create_text(
        x2_s - 15,
        y2_s - 10,
        text="Oferta",
        fill="#16a34a",
        font=("Segoe UI", 8, "bold"),
    )

    # Punto de Equilibrio
    if 0 <= q_eq <= max_q and 0 <= p_eq <= max_p:
      xeq, yeq = to_px(q_eq, p_eq)
      self.canvas.create_line(
          margin_l, yeq, xeq, yeq, dash=(3, 3), fill="#94a3b8"
      )
      self.canvas.create_line(
          xeq, yeq, xeq, margin_t + plot_h, dash=(3, 3), fill="#94a3b8"
      )
      self.canvas.create_oval(
          xeq - 5,
          yeq - 5,
          xeq + 5,
          yeq + 5,
          fill="#0f172a",
          outline="white",
          width=1.5,
      )
      self.canvas.create_text(
          xeq + 32,
          yeq - 10,
          text=f"Eq (${p_eq:.1f})",
          font=("Segoe UI", 8, "bold"),
          fill="#0f172a",
      )

    # Línea de Precio Actual y puntos Qd / Qs
    _, yp = to_px(0, P)
    x_qd, _ = to_px(min(max_q, qd), P)
    x_qs, _ = to_px(min(max_q, qs), P)

    self.canvas.create_line(
        margin_l, yp, margin_l + plot_w, yp, fill="#dc2626", width=1.5, dash=(2, 2)
    )

    if abs(qd - qs) > 1.5:
      color_brecha = "#fecaca" if qd > qs else "#fef08a"
      self.canvas.create_rectangle(
          min(x_qd, x_qs),
          yp - 5,
          max(x_qd, x_qs),
          yp + 5,
          fill=color_brecha,
          outline="",
      )

    self.canvas.create_oval(
        x_qd - 5,
        yp - 5,
        x_qd + 5,
        yp + 5,
        fill="#2563eb",
        outline="white",
        width=1.5,
    )
    self.canvas.create_text(
        x_qd,
        yp + 13,
        text=f"Qd={qd:.0f}",
        fill="#2563eb",
        font=("Segoe UI", 8, "bold"),
    )

    self.canvas.create_oval(
        x_qs - 5,
        yp - 5,
        x_qs + 5,
        yp + 5,
        fill="#16a34a",
        outline="white",
        width=1.5,
    )
    self.canvas.create_text(
        x_qs,
        yp - 13,
        text=f"Qs={qs:.0f}",
        fill="#16a34a",
        font=("Segoe UI", 8, "bold"),
    )

    # Actualizar indicadores
    diff = qd - qs
    if abs(diff) <= 1.5:
      self.lbl_estado_mercado.config(text="✅ EQUILIBRIO", fg="#16a34a")
    elif diff > 0:
      self.lbl_estado_mercado.config(
          text=f"⚠️ ESCASEZ (-{diff:.0f})", fg="#dc2626"
      )
    else:
      self.lbl_estado_mercado.config(
          text=f"📦 EXCEDENTE (+{abs(diff):.0f})", fg="#d97706"
      )

    self.lbl_datos_mini.config(
        text=f"P: ${P:.1f} | Qd: {qd:.0f} | Qs: {qs:.0f} | Eq: ${p_eq:.1f}"
    )

  # =========================================================================
  # LÓGICA DEL QUIZ Y RETROALIMENTACIÓN PEDAGÓGICA
  # =========================================================================
  def generar_preguntas_adicionales(self):
    """20 preguntas únicas por nivel adicional a las 10 ya existentes."""
    nuevas = []

    def agregar(nivel, tema, enunciado, opciones, correcta, explicacion):
      nuevas.append({
          "dificultad": nivel,
          "tema": tema,
          "pregunta": enunciado,
          "opciones": opciones,
          "correcta": correcta,
          "retro_ok": explicacion,
          "retro_error": ["Revisa este concepto: " + explicacion] * 3,
      })

    productos = [
        "pan",
        "bicicletas",
        "cuadernos",
        "zapatos",
        "manzanas",
        "computadores",
        "poleras",
        "juguetes",
        "arroz",
        "lámparas",
    ]
    for producto in productos:
      agregar(
          "Básica",
          "Ley de la demanda",
          (
              f"Si aumenta el precio de {producto} y todo lo demás se mantiene,"
              " ¿qué pasa con la cantidad demandada?"
          ),
          ["Disminuye.", "Aumenta.", "No cambia nunca."],
          0,
          (
              "Al subir el precio propio de un bien, suele disminuir su"
              " cantidad demandada."
          ),
      )
      agregar(
          "Básica",
          "Ley de la oferta",
          (
              f"Si aumenta el precio de {producto} y los costos no cambian,"
              " ¿qué sucede con la cantidad ofertada?"
          ),
          ["Disminuye.", "Aumenta.", "La oferta desaparece."],
          1,
          (
              "Un mayor precio incentiva a ofrecer más, moviéndose sobre la"
              " curva de oferta."
          ),
      )

    casos_demanda = [
        ("helados", "una ola de calor", "aumenta"),
        ("paraguas", "se pronostican lluvias", "aumenta"),
        ("entradas de cine", "mejoran las preferencias por el cine", "aumenta"),
        ("bicicletas", "crece la población que las utiliza", "aumenta"),
        ("té", "más personas prefieren el té", "aumenta"),
        ("abrigos", "se aproxima un invierno muy frío", "aumenta"),
        ("refrescos", "los compradores prefieren agua", "disminuye"),
        (
            "periódicos impresos",
            "los lectores migran a formatos digitales",
            "disminuye",
        ),
        ("entradas a un evento", "disminuye el interés del público", "disminuye"),
        ("ropa de verano", "comienza la temporada fría", "disminuye"),
    ]
    for producto, evento, direccion in casos_demanda:
      bien = f"La demanda de {producto} {direccion}."
      alternativas = [
          bien,
          f"La oferta de {producto} aumenta automáticamente.",
          "Solo hay movimiento sobre la curva por cambio del precio propio.",
      ]
      agregar(
          "Intermedia",
          "Factores de demanda",
          (
              f"En el mercado de {producto}, {evento}. Sin cambiar su precio"
              " inicial, ¿qué ocurre?"
          ),
          alternativas,
          0,
          (
              "El cambio de preferencias, clima o población es externo al"
              f" precio: la demanda {direccion}."
          ),
      )

    casos_oferta = [
        ("pan", "baja el costo de la harina", "aumenta"),
        ("tomates", "una cosecha abundante mejora la producción", "aumenta"),
        ("zapatos", "una máquina reduce el tiempo de fabricación", "aumenta"),
        ("muebles", "se abarata la madera", "aumenta"),
        ("computadores", "mejora la productividad de las fábricas", "aumenta"),
        ("café", "una sequía destruye parte de la cosecha", "disminuye"),
        ("trigo", "sube mucho el costo de fertilizantes", "disminuye"),
        ("ropa", "una falla paraliza varias fábricas", "disminuye"),
        ("transporte", "se encarece fuertemente el combustible", "disminuye"),
        ("frutas", "una helada daña los cultivos", "disminuye"),
    ]
    for producto, evento, direccion in casos_oferta:
      agregar(
          "Intermedia",
          "Factores de oferta",
          (
              f"En el mercado de {producto}, {evento}. ¿Qué efecto tiene sobre"
              " la curva de oferta?"
          ),
          [
              f"La oferta {direccion}.",
              "La demanda aumenta necesariamente.",
              "No se modifica ninguna curva.",
          ],
          0,
          (
              "Una variación de los costos o de la tecnología afecta la"
              f" producción: la oferta {direccion}."
          ),
      )

    # Preguntas avanzadas: valores distintos y resultados verificables.
    for i in range(10):
      a = 100 + 10 * i
      c = 20 + 2 * i
      b = 1 + (i % 3)
      pe = (a - c) // (2 * b) if (a - c) % (2 * b) == 0 else (a - c) / (2 * b)
      opciones = [f"${pe:g}", f"${pe + 10:g}", f"${max(0, pe - 10):g}"]
      agregar(
          "Avanzada",
          "Cálculo de equilibrio",
          (
              f"Si Qd = {a} - {b}P y Qs = {c} + {b}P, ¿cuál es el precio de"
              " equilibrio?"
          ),
          opciones,
          0,
          (
              f"Igualando Qd y Qs: {a} - {b}P = {c} + {b}P, por tanto P ="
              f" {pe:g}."
          ),
      )
    for i in range(10):
      a = 120 + i * 10
      c = 10 + i * 3
      p_actual = 20 + i * 2
      qd = a - p_actual
      qs = c + p_actual
      diferencia = qd - qs
      situacion = (
          "escasez"
          if diferencia > 0
          else "excedente"
          if diferencia < 0
          else "equilibrio"
      )
      agregar(
          "Avanzada",
          "Desequilibrio cuantitativo",
          (
              f"Con Qd = {a} - P y Qs = {c} + P, si P = {p_actual}, ¿cuál es el"
              " resultado?"
          ),
          [
              f"{situacion.capitalize()} de {abs(diferencia)} unidades.",
              f"Equilibrio de {qd} unidades.",
              f"Excedente de {abs(diferencia) + 20} unidades.",
          ],
          0,
          (
              f"Qd = {qd}, Qs = {qs}; la diferencia Qd - Qs es {diferencia}."
              f" Hay {situacion} de {abs(diferencia)} unidades."
          ),
      )
    return nuevas

  def seleccionar_preguntas(self):
    """Selecciona la cantidad exacta y sin repeticiones, en el nivel elegido."""
    nivel = self.dificultad_quiz.get()
    disponibles = [
        q
        for q in self.banco_preguntas
        if nivel == "Todas" or q["dificultad"] == nivel
    ]
    cantidad = int(self.cantidad_quiz.get())
    return random.sample(disponibles, cantidad)

  def iniciar_quiz(self):
    self.reiniciar_quiz()
    self.combo_cantidad.configure(state="disabled")
    self.combo_dificultad.configure(state="disabled")
    self.btn_iniciar_quiz.pack_forget()
    self.area_quiz.pack(fill="both", expand=True)

  def volver_a_configuracion(self):
    self.area_quiz.pack_forget()
    self.combo_cantidad.configure(state="readonly")
    self.combo_dificultad.configure(state="readonly")
    self.btn_iniciar_quiz.pack(fill="x", pady=(0, 10))
    self.lbl_veredicto.config(text="ESTADO: LISTO PARA EVALUAR", fg="#facc15")
    self.lbl_diagnostico.config(
        text="Configura un nuevo cuestionario y presiona Iniciar."
    )

  def cargar_pregunta(self):
    self.respuesta_seleccionada.set(-1)
    self.lbl_feedback.config(text="")
    self.btn_verificar.config(state="normal")
    self.btn_siguiente.config(state="disabled")

    q = self.preguntas[self.idx_pregunta]
    self.lbl_progreso_quiz.config(
        text=(
            f"Pregunta {self.idx_pregunta + 1} de {len(self.preguntas)}  • "
            f" Tema: {q['tema']} ({q['dificultad']})"
        )
    )
    self.lbl_pregunta.config(text=f"{self.idx_pregunta + 1}. {q['pregunta']}")

    for i, opcion in enumerate(q["opciones"]):
      self.radios[i].config(text=opcion, state="normal", bg="#f8fafc")

  def verificar_respuesta(self):
    seleccion = self.respuesta_seleccionada.get()
    if seleccion == -1:
      messagebox.showwarning(
          "Atención", "Selecciona una opción antes de verificar."
      )
      return

    q = self.preguntas[self.idx_pregunta]
    for i, rb in enumerate(self.radios):
      rb.config(state="disabled")
      if i == q["correcta"]:
        rb.config(bg="#dcfce7")
      elif i == seleccion:
        rb.config(bg="#fee2e2")

    self.btn_verificar.config(state="disabled")
    self.respondidas += 1

    if seleccion == q["correcta"]:
      self.puntaje += 1
      self.lbl_feedback.config(text=f"✅ {q['retro_ok']}", fg="#15803d")
    else:
      self.temas_fallados.append(q["tema"])
      motivo_error = q["retro_error"][seleccion]
      self.lbl_feedback.config(
          text=f"❌ Retroalimentación: {motivo_error}", fg="#b91c1c"
      )

    if self.idx_pregunta < len(self.preguntas) - 1:
      self.btn_siguiente.config(state="normal")

    self.actualizar_evaluacion()

  def siguiente_pregunta(self):
    if self.idx_pregunta < len(self.preguntas) - 1:
      self.idx_pregunta += 1
      self.cargar_pregunta()

  def reiniciar_quiz(self):
    self.idx_pregunta = 0
    self.puntaje = 0
    self.respondidas = 0
    self.temas_fallados = []
    self.preguntas = self.seleccionar_preguntas()
    self.cargar_pregunta()
    self.actualizar_evaluacion()

  def actualizar_evaluacion(self):
    total = len(self.preguntas)
    porcentaje = (self.puntaje / total) * 100
    self.barra_progreso["value"] = porcentaje
    self.lbl_score_detalle.config(
        text=(
            f"Aciertos: {self.puntaje} / {total}  |  Dominio:"
            f" {porcentaje:.0f}%"
        )
    )

    if self.respondidas == 0:
      self.lbl_veredicto.config(
          text="ESTADO: LISTO PARA EVALUAR", fg="#facc15"
      )
      self.lbl_diagnostico.config(
          text=(
              "Explora distintos escenarios en el simulador de la izquierda y"
              f" responde las {total} preguntas para recibir tu diagnóstico."
          )
      )
    elif self.respondidas < total:
      self.lbl_veredicto.config(
          text=f"ESTADO: EN PROGRESO ({self.respondidas}/{total} completadas)",
          fg="#38bdf8",
      )
      if self.temas_fallados:
        ultimo_fallo = self.temas_fallados[-1]
        self.lbl_diagnostico.config(
            text=(
                f"Nota parcial: {porcentaje:.0f}%. Revisa la retroalimentación"
                f" sobre '{ultimo_fallo}' antes de avanzar a la siguiente"
                " pregunta."
            )
        )
      else:
        self.lbl_diagnostico.config(
            text=(
                f"¡Excelente ritmo! Llevas {self.puntaje} de {self.respondidas}"
                " correctas. Sigue respondiendo para completar tu evaluación."
            )
        )
    else:
      if porcentaje >= 80:
        self.lbl_veredicto.config(
            text="🏆 DIAGNÓSTICO FINAL: APRENDIZAJE LOGRADO", fg="#4ade80"
        )
        if self.puntaje == total:
          detalle = (
              "Dominas al 100% la diferencia entre desplazamientos de curva y"
              " movimientos por precio, así como el equilibrio y los"
              " desequilibrios."
          )
        else:
          detalle = (
              f"Aprobado con {porcentaje:.0f}%. Solo te sugerimos practicar un"
              " poco más en el simulador el tema:"
              f" '{self.temas_fallados[0]}'."
          )
        self.lbl_diagnostico.config(text=detalle)
      else:
        self.lbl_veredicto.config(
            text="📚 DIAGNÓSTICO FINAL: REQUIERE REFUERZO PRÁCTICO", fg="#f87171"
        )
        temas = ", ".join(dict.fromkeys(self.temas_fallados))
        self.lbl_diagnostico.config(
            text=(
                f"Obtuviste {porcentaje:.0f}%. Recomendación: mueve los"
                " deslizadores 1, 2 y 3 en el gráfico izquierdo para observar"
                f" cómo funcionan: {temas}. Luego pulsa 'Reiniciar'."
            )
        )


if __name__ == "__main__":
  root = tk.Tk()
  app = SimuladorEconomiaApp(root)
  root.mainloop()