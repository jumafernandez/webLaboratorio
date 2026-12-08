"""Proyectos del LICDIA: datos de cada página /proyectos/<slug>/.

El texto de cada proyecto sale de lo que se presentó en la convocatoria o de la resolución que lo aprueba
(la fuente va en `fuente`, que no se publica). No se redacta contenido nuevo.

Las publicaciones vinculadas no se cargan acá: cada publicación de tools/publicaciones/gen_pubs_data.py
lleva en `proyectos` los slugs de los proyectos a los que pertenece (puede ser más de uno).
"""

TIPOS = {
    "investigacion": "Proyecto de investigación",
    "extension": "Proyecto de extensión",
    "transferencia": "Proyecto de transferencia",
}

# Personas del laboratorio con foto en la sección Equipo de la portada
PERSONAS = {
    "fernandez": ("Mg. Juan Manuel Fernández", "/assets/img/team/1.jpg"),
    "matuk": ("Dra. Rosana Matuk", "/assets/img/team/2.jpg"),
    "petrocelli": ("Dr. David Petrocelli", "/assets/img/team/24.jpg"),
    "gasch": ("Mg. Diego Gasch", "/assets/img/team/gasch.jpeg"),
    "elsesser": ("Ing. Tomás Elsesser", "/assets/img/team/Elsesser.jpeg"),
    "errecalde": ("Dr. Marcelo Errecalde", "/assets/img/team/13.jpg"),
}

# Los 13 proyectos, en el orden de las tarjetas de la portada. Solo los que tienen `resumen` tienen página.
PROYECTOS = [
    dict(slug="llm-nube", tipo="investigacion", vigente=True,
         titulo="Modelos de lenguaje a gran escala sobre infraestructura basada en computación en la nube para la "
                "implementación de soluciones de Inteligencia Artificial Generativa"),
    dict(slug="ipac-clementina", tipo="investigacion", vigente=True,
         titulo="Fine-tuning y adaptación de Modelos de Lenguaje abiertos en Infraestructura HPC para aplicaciones "
                "de dominio específico"),
    dict(
        slug="agentes-neurosimbolicos", tipo="investigacion", vigente=True,
        titulo="Agentes neuro-simbólicos para sistemas de diálogo orientado a tareas: integración de modelos de "
               "lenguaje y planificación simbólica a partir de flujos conversacionales inducidos",
        fuente="Drive: «(Proyecto) Agentes híbridos para sistemas de diálogo orientado a tareas» (presentación a la "
               "convocatoria); resolución y vigencia, de la ventana del proyecto en la portada",
        convocatoria="Proyectos de Investigación del Plan Nacional de Ciencia, Tecnología e Innovación 2030, "
                     "Desafío Nacional 8 (Tecnologías de la Información)",
        resolucion="Resolución Rector 000224-26",
        institucion="Universidad Nacional de Luján",
        vigencia="Junio 2026 – Junio 2029", inicio="2026-06", fin="2029-06",
        lineas=["dialogo", "lenguaje"],
        direccion=[("fernandez", "Director"), ("matuk", "Codirectora")],
        integrantes=["petrocelli", "gasch", "elsesser"],
        colaboradores=[("Marcelo Errecalde", "LIDIC, Universidad Nacional de San Luis", "errecalde"),
                       ("Sergio Burdisso", "Idiap Research Institute, Suiza", None)],
        resumen=[
            "El diálogo orientado a tareas constituye uno de los ámbitos más relevantes en la interacción "
            "humano-computadora, ya que permite que los sistemas no solo comuniquen información, sino que también "
            "asistan al usuario en la consecución de metas concretas. Los avances recientes en grandes modelos de "
            "lenguaje (LLM), impulsados por arquitecturas de tipo Transformer, han abierto nuevas posibilidades en "
            "este campo al dotar a los agentes conversacionales de una notable fluidez y capacidad de "
            "generalización. Sin embargo, estas ventajas conviven con limitaciones significativas: inconsistencias, "
            "alucinaciones, falta de control sobre el flujo conversacional y carencias en el razonamiento de "
            "sentido común.",
            "Ante este panorama, la investigación contemporánea ha puesto en el centro la necesidad de enfoques "
            "híbridos que integren el poder representacional y generativo de los LLM con estructuras simbólicas "
            "que aporten robustez, verificabilidad y explicabilidad. En particular, se exploran estrategias "
            "neuro-simbólicas capaces de inducir de manera automática representaciones estructuradas a partir de "
            "datos conversacionales, reduciendo así la dependencia de anotaciones manuales y mejorando la "
            "capacidad de generalización de los modelos.",
            "El presente proyecto se inscribe en esta línea de investigación, proponiendo la derivación de grafos "
            "de transición que capturen regiones de intención dentro de los diálogos y su formalización como "
            "procesos de decisión, sobre los cuales los LLM puedan operar bajo control simbólico. De este modo, se "
            "busca construir agentes capaces de mantener interacciones consistentes y seguras, combinando la "
            "flexibilidad de la generación neuronal con la estructura del razonamiento simbólico.",
            "La investigación contempla un trabajo experimental orientado al descubrimiento de estas "
            "representaciones simbólicas, su integración con modelos de lenguaje y el desarrollo de métricas que "
            "permitan evaluar la coherencia y robustez de los sistemas resultantes. El proyecto será llevado "
            "adelante en el Laboratorio de Investigación en Ciencia de Datos e Inteligencia Artificial de la UNLu, "
            "y contará con la participación de investigadores del Idiap (Suiza) y del Laboratorio de Investigación "
            "y Desarrollo en Inteligencia Computacional de la UNSL, ambos con amplia trayectoria en la temática. "
            "Esta articulación asegura no solo la viabilidad técnica, sino también la relevancia académica e "
            "internacional de los resultados esperados.",
        ],
        objetivo_general=(
            "Explorar y diseñar un enfoque híbrido para sistemas de diálogo orientado a tareas (TOD, task-oriented "
            "dialogs), integrando grandes modelos de lenguaje (LLM) y estructuras simbólicas derivadas de "
            "conversaciones reales, con el fin de favorecer agentes más consistentes, explicables y robustos."),
        objetivos_especificos=[
            "Derivar representaciones simbólicas de flujos de diálogo a partir de datos conversacionales no "
            "anotados, identificando regiones de intención y construyendo grafos de transición entre ellas.",
            "Formalizar dichos grafos como procesos de decisión (MDP), definiendo estados, acciones, transiciones y "
            "recompensas para razonar sobre políticas de interacción.",
            "Integrar un modelo de lenguaje bajo control simbólico/neuro-simbólico, restringiendo sus acciones al "
            "grafo inducido y aplicando validaciones que aseguren coherencia y explicabilidad.",
            "Diseñar métricas de similitud entre diálogos a partir de los grafos de transición inducidos, con el fin "
            "de evaluar la coherencia estructural y la variabilidad de las interacciones.",
        ],
        metodologia=[
            ("Derivación de representaciones simbólicas",
             "Se realizará un relevamiento y análisis de técnicas de inducción automática de estructuras simbólicas "
             "en diálogos, incluyendo clustering, segmentación semántica y modelado de intenciones. Como punto de "
             "partida se tomará el método de Burdisso et al. (2024), extendiéndolo para representar con mayor "
             "precisión regiones de intención y sus transiciones."),
            ("Formalización como procesos de decisión",
             "Los grafos de transición inducidos se formalizarán como procesos de decisión de Markov (MDP), "
             "definiendo estados, acciones y recompensas que permitan razonar sobre la progresión de los diálogos. "
             "Esta etapa permitirá sentar las bases de control simbólico y de planificación sobre los flujos "
             "conversacionales."),
            ("Integración híbrida con LLM",
             "Se explorarán esquemas en los cuales los LLM actúen como generadores bajo control "
             "simbólico/neuro-simbólico, restringiendo sus respuestas al grafo inducido y sometiéndolas a "
             "validaciones de coherencia y explicabilidad. Este paso busca garantizar un balance entre la "
             "flexibilidad del modelo neuronal y la estructura del razonamiento simbólico."),
            ("Evaluación y difusión",
             "Se desarrollarán métricas de similitud y robustez entre diálogos a partir de las estructuras "
             "inducidas, y se realizarán evaluaciones comparativas frente a sistemas basados exclusivamente en LLM."),
        ],
        resultados=[
            "Publicación de un marco metodológico que integre la inducción automática de estructuras simbólicas con "
            "el control neuro-simbólico de LLM, proporcionando lineamientos para el diseño de agentes híbridos en "
            "sistemas de diálogo orientado a tareas.",
            "Implementación y documentación de técnicas para la derivación de grafos de transición a partir de "
            "flujos conversacionales no anotados, formalizados como procesos de decisión de Markov (MDP), que "
            "permitan representar regiones de intención y guiar interacciones más consistentes.",
            "Desarrollo de prototipos de agentes híbridos que combinen la flexibilidad generativa de los LLM con la "
            "robustez y explicabilidad de los enfoques simbólicos, validados en escenarios experimentales de "
            "interacción humano-computadora.",
            "Diseño de métricas de coherencia estructural y similitud entre diálogos, orientadas a evaluar el grado "
            "de consistencia, robustez y variabilidad de los sistemas desarrollados en comparación con modelos "
            "basados exclusivamente en LLM.",
            "Generación de un repositorio de código abierto con scripts, modelos y herramientas desarrolladas "
            "durante el proyecto, facilitando su uso y adaptación por parte de la comunidad académica y "
            "profesional.",
            "Publicación de artículos científicos y estudios de caso que difundan los hallazgos en congresos y "
            "revistas de prestigio, consolidando la transferencia de resultados y buenas prácticas en el campo de "
            "la inteligencia artificial aplicada al diálogo.",
            "Fortalecimiento de la cooperación internacional entre el LICDIA (UNLu), el Idiap (Suiza) y el LIDIC "
            "(UNSL), favoreciendo la consolidación de redes de investigación y transferencia tecnológica en el área "
            "de agentes conversacionales híbridos.",
        ],
    ),
    dict(slug="infraestructura-reproducible", tipo="investigacion", vigente=True,
         titulo="Infraestructura reproducible y escalable para el ciclo de vida de modelos de Inteligencia "
                "Artificial en entornos híbridos de cloud"),
    dict(slug="extraccion-informacion-ambiental", tipo="investigacion", vigente=True,
         titulo="Generación de herramientas de extracción de información ambiental"),
    dict(slug="alerta-temprana-mercedes", tipo="extension", vigente=True,
         titulo="Sistema de Alerta Temprana (SAT) de riesgo de abandono escolar en las Escuelas de la ciudad de "
                "Mercedes"),
    dict(slug="app-asperger", tipo="extension", vigente=True,
         titulo="Sistema de Información y Acompañamiento para Personas con Síndrome de Asperger: desarrollo de una "
                "aplicación móvil en articulación con la Asociación Asperger Argentina"),
    dict(slug="clasificacion-correos", tipo="investigacion", vigente=False,
         titulo="Clasificación Automática de Correos Electrónicos"),
    dict(slug="abandono-unlu", tipo="investigacion", vigente=False,
         titulo="Descubrimiento de patrones de comportamiento vinculados al abandono en la Universidad Nacional de "
                "Luján"),
    dict(slug="sistema-informacion-ambiental", tipo="extension", vigente=False,
         titulo="Sistemas de Información Ambiental Integrada para la gestión pública del Partido de Luján: "
                "Integración con una base de datos espaciales"),
    dict(slug="base-datos-espaciales-lujan", tipo="transferencia", vigente=False,
         titulo="Base de datos espaciales del Municipio de Luján"),
    dict(slug="ipc", tipo="transferencia", vigente=False,
         titulo="Desarrollo de un sistema para la obtención automática de datos para el Índice de Precios al "
                "Consumidor de la Provincia de Buenos Aires"),
    dict(slug="ensenanza-programacion", tipo="extension", vigente=False,
         titulo="Enseñanza de programación en escuelas secundarias de la zona de influencia de la Universidad "
                "Nacional de Luján"),
]
