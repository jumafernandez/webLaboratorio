"""Proyectos del LICDIA: datos de cada página /proyectos/<slug>/.

El texto de cada proyecto sale de lo que se presentó en la convocatoria, de la resolución que lo aprueba o de lo
que ya estaba publicado en el sitio (la fuente va en `fuente`, que no se publica). No se redacta contenido nuevo.

Las publicaciones vinculadas no se cargan acá: cada publicación de tools/publicaciones/gen_pubs_data.py
lleva en `proyectos` los slugs de los proyectos a los que pertenece (puede ser más de uno).

Equipo: lista de grupos (título, miembros). P(clave) es una persona del laboratorio con foto en la sección Equipo
de la portada (ver PERSONAS); X(nombre) es una persona sin foto en el sitio. Nunca se cargan DNI, teléfonos ni
correos personales, aunque estén en los formularios de presentación.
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
    "penas": ("Dr. Alberto Penas Steinhardt", "/assets/img/team/3.jpg"),
    "lanson": ("Dr. Daniel Lanson", "/assets/img/team/5.jpg"),
    "oloriz": ("Mg. Mario Oloriz", "/assets/img/team/7.jpg"),
    "delfino": ("Lic. Hugo Delfino", "/assets/img/team/20.jpg"),
    "romero": ("Alejandro Romero", "/assets/img/team/25.jpg"),
    "gasch": ("Mg. Diego Gasch", "/assets/img/team/gasch.jpeg"),
    "elsesser": ("Ing. Tomás Elsesser", "/assets/img/team/Elsesser.jpeg"),
    "racker": ("APU José Racker", "/assets/img/team/racker.jpeg"),
    "santillan": ("Lucas Sebastián Santillán", "/assets/img/team/santillan.jpeg"),
    "errecalde": ("Dr. Marcelo Errecalde", "/assets/img/team/13.jpg"),
    "cagnina": ("Dra. Leticia Cagnina", "/assets/img/team/14.jpg"),
    "gallozo": ("Ángel Gallozo", "/assets/img/team/19.jpg"),
    "tamasi": ("Francisco Tamasi", "/assets/img/team/tamasi.jpg"),
    "romero_ap": ("Ana Paula Romero", "/assets/img/team/romeroA.jpg"),
    "marchetti": ("Sebastián Marchetti", "/assets/img/team/Marchetti.jpeg"),
}


def P(clave, rol=None, inst=None):
    """Persona del laboratorio (con foto)."""
    return {"clave": clave, "rol": rol, "inst": inst}


def X(nombre, inst=None, rol=None):
    """Persona sin foto en el sitio."""
    return {"nombre": nombre, "inst": inst, "rol": rol}


UNSL = "LIDIC, Universidad Nacional de San Luis"
UNLU = "Universidad Nacional de Luján"

# Los 14 proyectos, en el orden de las tarjetas de la portada.
PROYECTOS = [
    dict(
        slug="llm-nube", tipo="investigacion", vigente=True,
        titulo="Modelos de lenguaje a gran escala sobre infraestructura basada en computación en la nube para la "
               "implementación de soluciones de Inteligencia Artificial Generativa",
        fuente="Texto: presentación a la convocatoria (PI2+A: LLM.docx, Drive). Datos formales: DISPPCD-CB 83/2025 "
               "(anexo I, orden de mérito 10) y DISPCD-CB 404/2025 (altas), en el corpus de rag-unlu",
        convocatoria="Proyectos de Investigación Institucionales Subsidiados del Departamento de Ciencias Básicas "
                     "(PI²+), Categoría A (convocatoria aprobada por Disposición CDD-CB 161/24)",
        resolucion="Disposición DISPPCD-CB 83/2025, ratificada por Disposición DISPCD-CB 110/2025",
        institucion=UNLU,
        vigencia="Enero 2025 – Diciembre 2027", inicio="2025-01", fin="2027-12",
        ficha_extra=[("Altas de integrantes", "Disposición DISPCD-CB 404/2025 (desde noviembre de 2025)")],
        lineas=["lenguaje", "dialogo"],
        equipo=[("Dirección", [P("fernandez", "Director")]),
                ("Grupo responsable", [P("petrocelli"), P("matuk")]),
                ("Integrantes", [P("gasch"), P("elsesser"), P("santillan"), P("racker")])],
        resumen=[
            "El lenguaje es una característica distintiva de la humanidad, y la conversación es su ámbito "
            "fundamental. La interacción conversacional entre máquinas y humanos ha sido una meta en la informática "
            "desde hace más de 70 años. Estas capacidades se investigan en el marco de la Inteligencia Artificial "
            "Generativa (IAG), la cual permite a las máquinas generar contenido nuevo y coherente en función de "
            "datos de entrenamiento, abarcando texto, imágenes, sonido y video.",
            "La IAG moderna se basa en redes neuronales, que comenzaron con modelos matemáticos simples y "
            "evolucionaron a través de diferentes desarrollos. En el ámbito del texto, las redes neuronales "
            "recurrentes LSTM y las incrustaciones de palabras mejoraron significativamente el procesamiento del "
            "lenguaje natural. Las redes neuronales generativas adversarias y la arquitectura de transformers, que "
            "revolucionaron el campo, se destacan en la creación de contenido coherente y relevante. Modelos como "
            "GPT-3 y LLaMA han establecido nuevos estándares, demostrando la capacidad de los modelos de lenguaje a "
            "gran escala (LLM) para adaptarse a diversas tareas. Los LLM, al ser pre-entrenados con grandes "
            "volúmenes de datos, adquieren habilidades generales que pueden ajustarse a nuevas tareas específicas "
            "mediante técnicas de fine-tuning.",
            "Entre las técnicas de fine-tuning más relevantes, el método clásico ajusta todos los parámetros del "
            "modelo, siendo efectivo pero computacionalmente costoso. Las estrategias basadas en adapter tuning, "
            "Compacter y BitFit ofrecen alternativas eficientes y modulares. Recientemente, LoRA y sus variantes "
            "han demostrado ser métodos eficientes sin el alto costo computacional de ajustar todos los parámetros.",
            "Por su parte, la implementación de infraestructuras en la nube facilita el escalamiento y despliegue "
            "de estos modelos, permitiendo una adaptación rápida y efectiva a diferentes áreas de aplicación. En "
            "conclusión, la combinación de técnicas avanzadas de reentrenamiento y adaptación de LLM, junto con el "
            "uso de infraestructura en la nube, proporciona un marco robusto para desarrollar soluciones "
            "innovadoras y efectivas.",
            "En este marco, el objetivo principal de este proyecto consiste en re-entrenar y utilizar modelos de "
            "lenguaje a gran escala de código abierto para crear soluciones basadas en IAG que aborden problemas "
            "específicos en diversos dominios. Para lograrlo se propone desplegar la infraestructura necesaria en "
            "plataformas de computación en la nube, garantizando escalabilidad y eficiencia.",
        ],
        objetivo_general=(
            "El objetivo general de este proyecto consiste en re-entrenar, adaptar (fine-tuning) y utilizar modelos "
            "de lenguaje a gran escala (LLM) de código abierto, desplegados en infraestructura de computación en la "
            "nube, para crear soluciones basadas en IAG que aborden diversos problemas de dominios específicos."),
        objetivos_especificos=[
            "Analizar y seleccionar los modelos de lenguaje a gran escala más adecuados para diferentes "
            "aplicaciones, considerando su rendimiento, arquitectura y capacidad de adaptación a nuevas tareas.",
            "Implementar la infraestructura necesaria para el entrenamiento, reentrenamiento y despliegue de los "
            "modelos generativos sobre plataformas nativas o híbridas de computación en la nube, garantizando "
            "escalabilidad y eficiencia.",
            "Optimizar los modelos seleccionados mediante técnicas de adaptación, reentrenamiento y fine-tuning "
            "para optimizar los modelos seleccionados, mejorando su capacidad de generar contenido coherente y "
            "relevante en contextos específicos.",
            "Desarrollar soluciones basadas en IAG utilizando los LLM adaptados y re-entrenados para abordar "
            "problemas específicos vinculados al procesamiento de lenguaje natural, generación de texto, traducción "
            "automática y otras aplicaciones relevantes.",
            "Explorar y aplicar técnicas de reducción de costos y optimización de recursos en la nube para el "
            "entrenamiento de modelos de lenguaje a gran escala, mejorando la sostenibilidad y la accesibilidad de "
            "la tecnología.",
            "Diseñar e implementar estrategias de despliegue continuo específicas para modelos de inteligencia "
            "artificial generativa, permitiendo actualizaciones rápidas y fiables en entornos de producción.",
            "Convertir las pruebas de conceptos (PoC) en casos de uso operativos y escalables, listos para ser "
            "desplegados en ambientes productivos.",
        ],
        metodologia_texto=[
            ("Enfoque:",
             "El presente proyecto se enmarca en un enfoque interdisciplinario y tecnológico que busca potenciar la "
             "utilización de modelos de lenguaje de gran escala (LLM) de código abierto en la generación de "
             "soluciones basadas en IAG. Se promueve la integración de conocimientos provenientes de la "
             "inteligencia artificial, el procesamiento de lenguaje natural y la computación en la nube, sumado al "
             "know-how propio de los problemas a abordar para desarrollar herramientas innovadoras que puedan ser "
             "aplicadas en múltiples dominios específicos."),
            ("Procedimiento:",
             "El procedimiento propuesto se organiza en 4 etapas que se describen a continuación:"),
            ("1ra etapa:",
             "Se centrará en el análisis y selección de modelos. Inicialmente, se realizará un relevamiento "
             "bibliográfico sobre los modelos de lenguaje de escala más recientes, analizando artículos "
             "científicos, reportes técnicos y estudios de caso. Posteriormente, se realizará una selección "
             "preliminar de los modelos más adecuados en función de su rendimiento, arquitectura y capacidad de "
             "adaptación a nuevas tareas, considerando factores como la escalabilidad, eficiencia en el uso de "
             "recursos y disponibilidad de datos de entrenamiento."),
            ("2da etapa:",
             "Se implementarán técnicas de adaptación y re-entrenamiento de estos LLM. Los modelos se "
             "personalizarán para contextos específicos en función de los problemas a abordar, previamente "
             "relevados y documentados, mediante el uso de datos adicionales relevantes para las tareas "
             "seleccionadas."),
            "Para ello se desplegará la infraestructura necesaria en plataformas de computación en la nube a fin de "
            "soportar el entrenamiento y reentrenamiento de los modelos, asegurando escalabilidad y eficiencia en "
            "el procesamiento de grandes volúmenes de datos.",
            ("3ra etapa:",
             "se centrará en el desarrollo de soluciones basadas en IA que resuelvan los desafíos documentados. Se "
             "desarrollarán aplicaciones concretas utilizando los modelos adaptados y re-entrenados para resolver "
             "problemas específicos en el ámbito del procesamiento de lenguaje natural, generación de texto y "
             "traducción automática, entre otros. Se espera poder desplegar los modelos en producción y validar su "
             "desempeño en escenarios reales."),
            ("4ta etapa:",
             "se llevará a cabo la evaluación y mejora continua de las soluciones desarrolladas. Se aplicarán "
             "métricas cualitativas y cuantitativas para evaluar la precisión, coherencia y relevancia del "
             "contenido generado por los modelos, realizando pruebas empíricas y estudios de caso para validar la "
             "eficacia de las soluciones. Con base en los resultados de las evaluaciones, se implementarán mejoras "
             "iterativas, optimizando continuamente los modelos y las soluciones generativas, tratando de abordar "
             "-si bien su análisis profundo escapa al alcance de este proyecto- desafíos éticos y de privacidad "
             "relacionados con el uso de datos de entrenamiento y la generación de contenido."),
        ],
        metodologia_cierre=(
            "Finalmente se procederá a la publicación y difusión de los resultados. Para ello se documentará el "
            "proceso de investigación, los métodos implementados y los resultados obtenidos, y se publicarán "
            "artículos científicos que difundan los hallazgos y las innovaciones desarrolladas durante el proyecto. "
            "Además, se dará difusión de mejores prácticas y avances tecnológicos a través de conferencias, "
            "talleres y seminarios, y la colaboración con la comunidad científica y profesional."),
        resultados_texto=[
            "Con la ejecución de este proyecto de investigación se espera producir los siguientes aportes "
            "originales:",
        ],
        resultados=[
            "Publicación de un marco comparativo que detalle las características y el rendimiento de los modelos "
            "evaluados, proporcionando guías para su implementación en diferentes contextos.",
            "Implementación y documentación de metodologías efectivas de fine-tuning, incluyendo técnicas avanzadas "
            "como LoRA y sus variantes, que mejoren la coherencia y relevancia del contenido generado en "
            "aplicaciones específicas.",
            "Generación de un repositorio de código abierto que incluya scripts y herramientas para la "
            "implementación de estas técnicas, facilitando su uso y adaptación por parte de la comunidad "
            "científico-tecnológica y profesional.",
            "Desarrollo de aplicaciones innovadoras de procesamiento de lenguaje natural que resuelvan problemas "
            "reales y tangibles vinculados a la generación de texto, traducción automática y otras áreas "
            "relevantes, utilizando los LLM adaptados y re-entrenados.",
            "Publicación de estudios de caso y resultados de pruebas que analicen la efectividad de estas "
            "soluciones en resolver problemas específicos, evaluando mejoras en precisión, eficiencia y "
            "aplicabilidad.",
            "Documentación de la infraestructura necesaria para el entrenamiento, reentrenamiento y despliegue de "
            "LLM en entornos de computación en la nube.",
            "Publicación de guías técnicas y mejores prácticas para el uso de plataformas de computación en la nube "
            "en proyectos de IAG, facilitando la adopción y optimización de estas tecnologías.",
        ],
        secciones=[dict(id="presentacion", titulo="Presentación del proyecto", html=(
            '<div class="pr-embed pr-embed-diapos"><iframe src="https://docs.google.com/presentation/d/e/'
            '2PACX-1vTwa5hNuJbZPeHs3MhdZxmZHg2o_NvhBIKTjbMrqHFGMTV7o1fU4q-_ZQAT7WNGAqLt_Smcjp7JO8yY/pubembed?'
            'start=false&amp;loop=false&amp;delayms=3000" title="Presentación del proyecto" allowfullscreen '
            'loading="lazy"></iframe></div>'))],
    ),
    dict(
        slug="ipac-clementina", tipo="investigacion", vigente=True,
        titulo="Fine-tuning y adaptación de Modelos de Lenguaje abiertos en Infraestructura HPC para aplicaciones "
               "de dominio específico",
        fuente="Drive: IPAC.docx (presentación a la convocatoria IPAC); categoría y vigencia, de la ventana del "
               "proyecto en la portada",
        convocatoria="Iniciativa de Proyectos Acelerados de Cálculo (IPAC) para la utilización de la supercomputadora "
                     "Clementina XXI, categoría Proyectos de Cálculo Intensivo (PCI)",
        institucion="Universidad Nacional de Luján (institución beneficiaria)",
        vigencia="2025 – 2026", inicio="2025", fin="2026",
        ficha_extra=[("Cómputo solicitado", "3.620 horas GPU, 89.600 horas CPU y 2.350 GB de almacenamiento")],
        lineas=["hpc", "lenguaje"],
        equipo=[("Dirección", [P("fernandez", "Investigador responsable")]),
                ("Grupo principal", [P("errecalde", inst=UNSL), X("Verónica Gil Costa", UNSL),
                                     X("Eduardo Zamudio", "IIDII, Universidad Nacional de Misiones")]),
                ("Grupo de colaboradores", [P("petrocelli"), P("cagnina", inst=UNSL), P("matuk"), P("lanson"),
                                            P("penas"), X("Horacio Thompson", UNSL)])],
        resumen_rotulo="El proyecto",
        resumen=[
            "Esta propuesta es impulsada de manera conjunta por el Laboratorio de Investigación en Ciencia de Datos & "
            "Inteligencia Artificial (LICDIA) de la Universidad Nacional de Luján (UNLu), el Laboratorio de "
            "Investigación y Desarrollo en Inteligencia Computacional (LIDIC) de la Universidad Nacional de San Luis "
            "(UNSL) y un especialista del Instituto de Investigación Desarrollo e Innovación en Informática (IIDII) de "
            "la Universidad Nacional de Misiones (UNaM). La colaboración entre estos grupos de investigación se viene "
            "consolidando a lo largo de distintos proyectos en inteligencia artificial, aprendizaje automático y "
            "procesamiento de lenguaje natural, abordando problemáticas vinculadas a la minería de textos, la "
            "clasificación automática de información, la recopilación y análisis de datos económicos y el desarrollo "
            "de agentes inteligentes.",
            "En este sentido, los LLMs requieren una gran capacidad computacional tanto para su entrenamiento como para "
            "la inferencia (Kachris, 2024). Si bien la computación en la nube ha sido utilizada ampliamente para "
            "escalar estos modelos, la computación de alto desempeño (HPC) se presenta como una solución óptima para "
            "la optimización del ajuste fino y el entrenamiento distribuido en grandes volúmenes de datos (Patil & "
            "Pandhare, 2022). Herramientas como DeepSpeed y Fully Sharded Data Parallel (FSDP) permiten distribuir "
            "eficientemente el entrenamiento en múltiples GPUs, reduciendo costos y tiempos de cómputo (Heim et al., "
            "2022). Sin embargo, dado que Clementina XXI no cuenta con soporte para CUDA, este proyecto enfrentará el "
            "desafío adicional de adaptar estas estrategias a la infraestructura disponible, explorando alternativas "
            "en Intel Max Series GPUs mediante oneAPI y SYCL. Esto implica un esfuerzo extra en optimización y "
            "configuración para alcanzar niveles de eficiencia similares a los obtenidos en arquitecturas basadas en "
            "CUDA.",
            "El aprovechamiento de infraestructuras HPC para el ajuste y optimización de modelos LLMs permitirá mejorar "
            "su desempeño en aplicaciones de propósito específico, asegurando soluciones escalables y eficientes para "
            "dominios clave como seguridad, información espacial, biología, chatbots especializados, educación y "
            "matemática (Cruz & Franch Gutierrez, 2024).",
        ],
        objetivo_general=(
            "Explorar y desarrollar estrategias eficientes de fine-tuning y adaptación de modelos de lenguaje abiertos "
            "en infraestructura HPC, optimizando su aplicación en diversos dominios, con especial énfasis en la "
            "implementación de soluciones reales."),
        objetivos_especificos=[
            "Evaluar y optimizar estrategias avanzadas de fine-tuning, incluyendo LoRA, QLoRA, Adapter Tuning y "
            "técnicas emergentes como MoE y Soft Prompting, aprovechando la infraestructura HPC para permitir la "
            "adaptación de modelos de lenguaje a tareas específicas y mejorar la eficiencia computacional en términos "
            "de tiempos de entrenamiento y uso de recursos.",
            "Establecer criterios cuantificables para comparar modelos ajustados en español y medir su desempeño en "
            "tareas específicas.",
            "Implementar modelos de lenguaje adaptados en casos de uso concretos, priorizando aplicaciones en "
            "seguridad, información espacial, información biológica, chatbots sobre dominios específicos, educación y "
            "matemática, sin excluir otras áreas donde la optimización y adaptación de estos modelos pueda resultar "
            "beneficiosa.",
            "Generar repositorios abiertos, publicar artículos científicos y compartir herramientas prácticas para "
            "facilitar la adopción y replicabilidad de los resultados.",
        ],
    ),
    dict(
        slug="agentes-neurosimbolicos", tipo="investigacion", vigente=True,
        titulo="Agentes neuro-simbólicos para sistemas de diálogo orientado a tareas: integración de modelos de "
               "lenguaje y planificación simbólica a partir de flujos conversacionales inducidos",
        fuente="Drive: «(Proyecto) Agentes híbridos para sistemas de diálogo orientado a tareas» (presentación a la "
               "convocatoria); resolución, vigencia (24 meses desde el 1/6/2026) y equipo, de RR 224/2026",
        convocatoria="Proyectos de Investigación del Plan Nacional de Ciencia, Tecnología e Innovación 2030, "
                     "Desafío Nacional 8 (Tecnologías de la Información)",
        resolucion="Resolución Rector 224/2026",
        institucion=UNLU,
        vigencia="Junio 2026 – Mayo 2028", inicio="2026-06", fin="2028-05",
        ficha_extra=[("Código", "PNCTI 8-TI-001")],
        lineas=["dialogo", "lenguaje"],
        equipo=[("Dirección", [P("fernandez", "Director"), P("matuk", "Codirectora")]),
                ("Integrantes", [P("petrocelli"), P("gasch"), P("elsesser")]),
                ("Colaboradores externos", [P("errecalde", inst=UNSL),
                                            X("Sergio Burdisso", "Idiap Research Institute, Suiza")])],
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
    dict(
        slug="infraestructura-reproducible", tipo="investigacion", vigente=True,
        titulo="Infraestructura reproducible y escalable para el ciclo de vida de modelos de Inteligencia "
               "Artificial en entornos híbridos de cloud",
        fuente="Drive: «Infraestructura reproducible y escalable para el ciclo de vida de modelos de IA en entornos "
               "híbridos de Cloud» (presentación); aprobación, equipo y vigencia, de DISPCD-T 173/2026",
        convocatoria="Segunda Convocatoria a Proyectos de Investigación y/o Desarrollo Tecnológico del Departamento "
                     "de Tecnología (año 2025)",
        resolucion="Disposición DISPCD-T 173/2026",
        institucion=UNLU,
        vigencia="Junio 2026 – Diciembre 2030", inicio="2026-06", fin="2030-12",
        lineas=["hpc"],
        equipo=[("Dirección", [P("petrocelli", "Director"), P("fernandez", "Codirector")]),
                ("Integrantes", [X("Pablo Inchausti"), X("Pablo Nehuén Prados"), X("Mariano Rapaport"),
                                 X("María Laura Risiglione"), P("romero")])],
        resumen=[
            "El desarrollo reciente de la Inteligencia Artificial ha impulsado la creación de modelos de gran escala "
            "con capacidad para resolver tareas complejas en visión por computadora, procesamiento de lenguaje "
            "natural, análisis de datos estructurados y generación de contenido. Estos avances han expandido la "
            "frontera del conocimiento científico y tecnológico, pero también han incrementado los requerimientos de "
            "infraestructura y los desafíos asociados a la reproducibilidad, la sostenibilidad y la gobernanza de los "
            "sistemas. En este contexto, la posibilidad de entrenar, ajustar y desplegar modelos de IA de manera "
            "eficiente y controlada requiere infraestructuras flexibles, escalables y trazables, que integren buenas "
            "prácticas de ingeniería y permitan gestionar de forma integral el ciclo de vida de los modelos.",
            "La convergencia entre computación en la nube, tecnologías de contenedores, orquestación y automatización "
            "mediante MLOps, Infrastructure as Code (IaC) y Continuous Delivery for Machine Learning (CD4ML) abre "
            "nuevas oportunidades para desarrollar entornos híbridos que combinen recursos locales e infraestructura "
            "en la nube. Estas arquitecturas mixtas permiten equilibrar costo, rendimiento y soberanía de datos, "
            "potenciando la cooperación entre universidades, laboratorios de investigación, organismos públicos y "
            "sectores productivos. La adopción de prácticas reproducibles y sostenibles en estos ecosistemas "
            "constituye un paso decisivo hacia la consolidación de capacidades tecnológicas soberanas y hacia la "
            "transferencia efectiva del conocimiento científico en el campo de la inteligencia artificial.",
            "El objetivo del proyecto es diseñar e implementar una infraestructura reproducible y escalable para el "
            "ciclo de vida de modelos de Inteligencia Artificial en entornos híbridos de nube, integrando prácticas de "
            "MLOps, IaC y orquestación avanzada. El proyecto apunta a consolidar un ecosistema colaborativo y "
            "sostenible que fortalezca las capacidades tecnológicas de la Universidad Nacional de Luján y potencie la "
            "articulación con instituciones, organismos y sectores productivos en torno al desarrollo y la aplicación "
            "de la inteligencia artificial.",
        ],
        objetivo_general=(
            "Estudiar, diseñar y validar estrategias de infraestructura reproducible y escalable para el "
            "entrenamiento y despliegue de modelos de Inteligencia Artificial, integrando tecnologías de contenedores, "
            "orquestación y entornos híbridos de nube, con el fin de promover entornos sostenibles, portables y "
            "eficientes para la investigación, el desarrollo y la implementación práctica de soluciones basadas en "
            "Inteligencia Artificial."),
        objetivos_especificos=[
            "Analizar arquitecturas y marcos de referencia existentes para el despliegue de modelos de IA en entornos "
            "basados en contenedores, identificando buenas prácticas de MLOps, Infrastructure as Code y CD4ML "
            "aplicables a contextos académicos e institucionales con restricciones de recursos y requerimientos de "
            "soberanía de datos.",
            "Diseñar y documentar un modelo de arquitectura reproducible que combine infraestructura local con "
            "servicios de nube pública, explorando estrategias de orquestación híbrida, multi-cloud y offloading "
            "dinámico para balancear costos, rendimiento y soberanía de datos.",
            "Evaluar comparativamente herramientas de automatización (Terraform/OpenTofu, Ansible), orquestación "
            "(Kubernetes, k3s), monitoreo (Prometheus, Grafana) y gestión del ciclo de vida de modelos (MLflow, "
            "Kubeflow) en relación con su desempeño, portabilidad, costo operativo y curva de aprendizaje en entornos "
            "académicos.",
            "Implementar y validar entornos experimentales mediante el despliegue de modelos IA de lenguaje (LLMs con "
            "fine-tuning), visión por computadora y datos tabulares, priorizando frameworks de código abierto y "
            "midiendo métricas de rendimiento (latencia, throughput, utilización de recursos) y reproducibilidad.",
            "Analizar la sostenibilidad, eficiencia energética y optimización de costos de diferentes configuraciones "
            "de infraestructura (on-premise, cloud, híbrida), evaluando estrategias como uso de spot instances, "
            "auto-scaling, scheduling power-aware de GPUs y offloading selectivo según tipo de carga de trabajo.",
            "Diseñar e implementar pipelines de integración y despliegue continuo adaptados a Machine Learning (CD4ML) "
            "que incorporen los cinco pilares de reproducibilidad científica: versionado de código (Git), versionado "
            "de datos (DVC, Git LFS), versionado de modelos (registros de artefactos), logging de experimentos "
            "(MLflow, Weights & Biases) y definición reproducible de pipelines, asegurando trazabilidad, "
            "auditabilidad y replicabilidad de resultados mediante automatización del ciclo completo de "
            "entrenamiento, validación y despliegue.",
            "Difundir y transferir los resultados del proyecto mediante la elaboración de guías técnicas, "
            "publicaciones y talleres que promuevan la adopción de infraestructuras reproducibles de IA en "
            "instituciones académicas y organismos públicos.",
        ],
    ),
    dict(
        slug="extraccion-informacion-ambiental", tipo="investigacion", vigente=False,
        titulo="Generación de herramientas de extracción de información ambiental mediante técnicas de aprendizaje "
               "automático, a partir de bases de datos textuales. Su aplicación al caso del Municipio de Luján "
               "(provincia de Buenos Aires)",
        fuente="Texto: presentación a la convocatoria (PIMeI-2023.docx, Drive). Convocatoria y resolución: nota de "
               "creación del LICDIA y formulario CIC (Drive); vigencia y prórroga, RR 30/2026 (corpus de rag-unlu). "
               "Equipo: ventana de la portada; altas, DISPCD-CB 430/2024; pasantes, sección Equipo de la portada",
        convocatoria="Convocatoria 2023 a Proyectos de Investigación Multidisciplinarios e Interdepartamentales de la "
                     "Universidad Nacional de Luján",
        resolucion="Resolución Rector 388/23 (Disposición CDD-CB 9/24)",
        institucion="Universidad Nacional de Luján y Universidad Nacional de San Luis",
        vigencia="Diciembre 2023 – Diciembre 2026", inicio="2023-12", fin="2026-12",
        ficha_extra=[("Código", "PIMEI-2023-008"),
                     ("Bases", "Disposición SCyT 16/23"),
                     ("Prórroga", "Hasta el 1° de diciembre de 2026 (Resolución Rector 30/2026)"),
                     ("Altas de integrantes", "Disposición DISPCD-CB 430/2024 (desde febrero de 2024)")],
        lineas=["imagenes"],
        equipo=[("Dirección", [P("fernandez", "Director"), P("lanson", "Codirector")]),
                ("Integrantes", [P("errecalde", inst=UNSL), P("cagnina", inst=UNSL), P("petrocelli"),
                                 P("romero")]),
                ("Pasantes", [P("tamasi"), P("gallozo")])],
        resumen=[
            "El creciente desarrollo de técnicas de aprendizaje automático ha despertado un gran interés debido a "
            "su potencial para aportar a la producción de conocimiento ambiental de utilidad para la toma de "
            "decisiones informada en la gestión ambiental pública de escala local. En este sentido, el proyecto "
            "busca generar, mediante la aplicación de tales técnicas, y desde una perspectiva interdisciplinaria, "
            "herramientas conceptuales, metodológicas y técnicas para relevar, interpretar y extraer información "
            "ambiental para su publicación en el Sistema de Información Ambiental Integrada de Luján.",
            "Para ello, desde un enfoque enmarcado en el pensamiento complejo, el proyecto propone una primera "
            "instancia exploratoria orientada a fortalecer la integración disciplinar de conceptos, para avanzar "
            "luego en un balance teórico y experimental donde se complemente el análisis crítico de fuentes "
            "(técnica de investigación documental) de información ambiental sobre el área de estudio y el modelado, "
            "con el desarrollo de pruebas empíricas de software, algoritmos y métodos, a fin de construir una base "
            "de conocimiento que posibilite la implementación de los resultados en aplicaciones concretas como el "
            "Sistema de Información Ambiental Integrada de Luján (SIAI-Luján), sistema desarrollado en proyecto de "
            "extensión 2019-2022 cuya continuidad se encuentra en proceso de evaluación de la convocatoria 2023 en "
            "la Universidad Nacional de Luján.",
            "Si bien la investigación aplica al caso concreto del Municipio de Luján (provincia de Buenos Aires), "
            "se espera, en función del abordaje experimental, desarrollar un proceso general para este tipo de "
            "proyectos de extracción de información ambiental y la producción de conocimiento a partir de datos "
            "textuales con carácter general.",
        ],
        objetivo_general=(
            "El proyecto busca generar mediante la aplicación de técnicas de aprendizaje automático y desde una "
            "perspectiva interdisciplinaria, herramientas conceptuales, metodológicas y técnicas que permitan "
            "relevar, interpretar y extraer para su publicación en el Sistema de Información Ambiental Integrada de "
            "Luján, información ambiental vinculada al Municipio de Luján, que está disponible en diferentes "
            "repositorios de datos textuales de acceso público."),
        objetivos_especificos=[
            "Relevar el conocimiento existente sobre técnicas de aprendizaje automático aplicadas al análisis y "
            "extracción de información espacial a partir de datos textuales.",
            "Identificar datos textuales de diferentes orígenes que contengan información ambiental, integrando a "
            "través de su recuperación los documentos sobre la zona de interés.",
            "Desarrollar piezas de software que permitan recuperar e integrar los documentos que contengan "
            "información ambiental de interés desde los diferentes orígenes de datos.",
            "Integrar una base de conocimiento con los documentos de interés, representados a partir de diferentes "
            "estrategias de representación de textos.",
            "Entrenar modelos de aprendizaje automático para la extracción de información ambiental desde fuentes "
            "de datos textuales.",
            "Integrar las herramientas desarrolladas en el marco de este proyecto con el Sistema de Información "
            "Ambiental Integrada (SIAI-Luján), reforzando su utilidad en ámbitos profesionales, académicos y de "
            "gestión pública para la toma de decisiones.",
        ],
        metodologia_texto=[
            ("Enfoque:",
             "En el marco del pensamiento complejo, el presente proyecto de carácter interdisciplinario busca "
             "promover una mayor comprensión de la problemática y las potencialidades de la automatización de la "
             "información ambiental (relevamiento, análisis y sistematización). Promueve para ello la producción de "
             "un conocimiento emergente de la participación de las ciencias humanas, sociales y del campo "
             "ambiental, que integra elementos conceptuales de la geografía, del derecho y de la información, y que "
             "subraya el significado de las tecnologías que asisten a la gestión de los procesos de "
             "territorialización, en particular, el cumplido por las técnicas de aprendizaje automático y de los "
             "sistemas de información."),
            ("Procedimiento:",
             "Por tratarse de un tema vinculado a un área de vacancia del campo ambiental interdisciplinario del "
             "conocimiento, se justifica una instancia exploratoria del proyecto, destinada a familiarizarse "
             "fundamentalmente con la integración disciplinar de conceptos."),
            "La investigación aplica a un caso concreto: el Municipio de Luján (provincia de Buenos Aires), "
            "establecido como área de estudio del proyecto.",
            "El Proyecto propuesto tiene un balance teórico y experimental, donde se complementa el modelado con el "
            "desarrollo de pruebas empíricas de algoritmos y métodos. Además, se propone la implementación de "
            "aplicaciones concretas aptas para brindar soluciones a un caso concreto: el Sistema de Información "
            "Ambiental Integrada de Luján (SIAI-Luján). Prevé la realización de un relevamiento bibliográfico y "
            "análisis crítico de fuentes (técnica de investigación documental), respecto a fuentes de información "
            "ambiental sobre el área de estudio y relativo al estado del arte de la utilización de técnicas de "
            "aprendizaje automático para la extracción y recuperación de información espacial a partir de fuentes "
            "de datos textuales. Asimismo, se identificarán y seleccionarán los orígenes de datos textuales que "
            "contienen información ambiental de interés y se desarrollarán piezas de software para preprocesar, "
            "dotar de calidad, enriquecer a través de estrategias de feature engineering e integrar los documentos "
            "que aporten información ambiental del Municipio de Luján. A partir de la base de conocimiento "
            "integrada, se aplicarán técnicas de aprendizaje automático, y se explorará la mejor configuración de "
            "parámetros para las técnicas. En función del abordaje experimental, se espera desarrollar un proceso "
            "general para este tipo de proyectos de extracción de información para la producción de conocimiento "
            "ambiental a partir de textos con carácter general.",
        ],
        metodologia_cierre=(
            "Por último, se integrarán los resultados en el SIAI-Luján para su publicación y puesta a disposición "
            "de los usuarios de dicho sistema."),
        resultados_texto=[
            "De concretarse la ejecución de este proyecto de investigación, se espera producir los siguientes "
            "aportes originales:",
        ],
        resultados=[
            "Diseño e integración de una base de conocimiento con los documentos textuales que contengan "
            "información espacial del Municipio de Luján.",
            "Desarrollo de piezas de software capaces de obtener de forma automática documentos textuales con "
            "información espacial del Municipio de Luján.",
            "Diseño y desarrollo de una propuesta de proceso general para la aplicación de técnicas de aprendizaje "
            "automático a la extracción de información ambiental a partir de bases de datos textuales.",
            "Elaboración de modelos que permitan extraer información territorial desde orígenes de datos textuales "
            "y validar esta información, así como su performance.",
            "Integración de las herramientas desarrolladas en el marco de este proyecto con otras herramientas de "
            "gestión del territorio como las desarrolladas en la UNLu (SIAI-Luján), reforzando su utilidad en "
            "ámbitos profesionales, académicos y de gestión pública para la toma de decisiones.",
        ],
    ),
    dict(
        slug="alerta-temprana-mercedes", tipo="extension", vigente=True,
        titulo="Sistema de Alerta Temprana (SAT) de riesgo de abandono escolar en las Escuelas de la ciudad de "
               "Mercedes",
        fuente="Drive: «Formulario_Proyectos_Extension_RESHCS579-17 ALERTAS TEMPRANAS.docx» (presentación); aval, "
               "DISPCD-CB 181/2025; vigencia, de la ventana de la portada",
        convocatoria="Convocatoria General UNLu 2025 a Proyectos y Acciones de Extensión",
        resolucion_rotulo="Aval departamental",
        resolucion="Disposición PCDD-CB 141/25, ratificada por Disposición DISPCD-CB 181/2025",
        institucion=UNLU,
        articulacion="Municipalidad de Mercedes (Área de Educación)",
        vigencia="Julio 2025 – Julio 2028", inicio="2025-07", fin="2028-07",
        lineas=["educacion"],
        equipo=[("Dirección", [X("Mg. Claudia Susana Ortiz", rol="Directora"), P("fernandez", "Codirector")]),
                ("Integrantes", [X("Lic. Walter Fabián Panessi"), X("Lic. María Florencia Comalini")]),
                ("Estudiantes", [P("gallozo"), X("Mateo Javier Ausqui"), X("Juan Cruz Rodríguez"),
                                 X("Yuri Arancibia Vieira"), P("santillan")])],
        resumen=[
            "Este proyecto nace a partir de una propuesta presentada por el Área de Educación del Municipio de "
            "Mercedes al Rectorado de la Universidad Nacional de Luján, con el propósito de desarrollar un Sistema de "
            "Alerta Temprana (SAT) para la detección y abordaje del riesgo de abandono escolar en instituciones "
            "educativas del partido de Mercedes.",
            "La iniciativa será llevada adelante por docentes de la Licenciatura en Sistemas de Información de la "
            "UNLu, en articulación con los equipos técnicos y profesionales del Municipio. La propuesta busca abordar "
            "de manera conjunta una problemática creciente: las trayectorias educativas interrumpidas, inestables o "
            "desvinculadas del sistema escolar. Se parte de la premisa de que una asistencia sostenida es fundamental "
            "para el fortalecimiento de los aprendizajes y para garantizar el derecho a la educación.",
            "El SAT se concibe como una herramienta tecnológica que permita a las instituciones educativas identificar "
            "tempranamente señales de alerta vinculadas a la inasistencia y al riesgo de deserción, generando así "
            "condiciones para intervenciones oportunas y articuladas. El diseño contempla no solo el desarrollo del "
            "software, sino también la construcción participativa de protocolos de intervención y un marco ético y "
            "normativo para la protección de datos personales.",
            "El proyecto se apoya en un enfoque interdisciplinario, combinando saberes de las tecnologías de la "
            "información, la educación y las políticas públicas. Se aspira a implementar una prueba piloto en al menos "
            "una escuela del partido de Mercedes, con vistas a construir un modelo replicable en otros contextos.",
            "Los Sistemas de Alerta Temprana constituyen una herramienta estratégica para las políticas educativas "
            "orientadas a la inclusión y la permanencia escolar. Su desarrollo local, con participación activa del "
            "Estado municipal y la universidad pública, representa una apuesta concreta por una educación más "
            "equitativa y atenta a las trayectorias reales de las y los estudiantes.",
        ],
        objetivo_general=(
            "Diseñar, desarrollar e implementar un Sistema de Alerta Temprana (SAT) orientado a la detección del riesgo "
            "de abandono escolar, con el objetivo de ser aplicado como prueba piloto en al menos una institución "
            "educativa del partido de Mercedes (Buenos Aires). Este sistema se propone contribuir a la mejora de las "
            "trayectorias escolares mediante intervenciones oportunas, articulando tecnología, información y acción "
            "territorial."),
        objetivos_especificos=[
            "Identificar el nivel educativo y las instituciones del partido de Mercedes que participarán en la prueba "
            "piloto del SAT.",
            "Relevar y definir los requisitos funcionales y no funcionales del sistema de alerta temprana, en "
            "articulación con el Municipio y las escuelas.",
            "Diseñar y desarrollar el software del SAT, modelando los casos de uso y contemplando criterios de "
            "usabilidad, privacidad de datos y sostenibilidad.",
            "Implementar el SAT en la institución seleccionada y acompañar su puesta en marcha mediante protocolos de "
            "intervención y capacitaciones.",
            "Evaluar el funcionamiento del SAT en la prueba piloto, identificando mejoras y estrategias para su posible "
            "expansión a otras instituciones.",
        ],
        metodologia_texto=["El trabajo se organizará en etapas secuenciales que incluyen:"],
        metodologia=[
            "Reuniones de coordinación entre el equipo de la UNLu y el Área de Educación del Municipio de Mercedes.",
            "Relevamiento de información en las instituciones educativas, mediante entrevistas y talleres con equipos "
            "directivos y docentes.",
            "Definición de requisitos del sistema y modelado de casos de uso.",
            "Desarrollo iterativo del software, con validaciones parciales y ajustes en función del feedback de los "
            "usuarios.",
            "Implementación piloto del SAT en una o más escuelas seleccionadas.",
            "Capacitación a los usuarios institucionales y acompañamiento en la puesta en funcionamiento.",
            "Evaluación de resultados y propuesta de mejoras para su escalabilidad futura.",
        ],
        metodologia_cierre="La metodología combinará enfoques de trabajo participativo, iterativo y de "
                           "investigación-acción.",
    ),
    dict(
        slug="app-asperger", tipo="extension", vigente=True,
        titulo="Sistema de Información y Acompañamiento para Personas con Síndrome de Asperger: desarrollo de una "
               "aplicación móvil en articulación con la Asociación Asperger Argentina",
        fuente="Drive: «Proyecto sobre APP Asperger» (presentación); aval y equipo, de DISPPCD-T 78/2026 y "
               "DISPCD-T 147/2026; vigencia, de la ventana de la portada",
        convocatoria="Convocatoria General 2026 a Proyectos y Acciones de Extensión (Disposición DSECEXT 6/26)",
        resolucion_rotulo="Aval departamental",
        resolucion="Disposición DISPPCD-T 78/2026, ratificada por Disposición DISPCD-T 147/2026",
        institucion=UNLU,
        articulacion="Asociación Asperger Argentina",
        vigencia="Septiembre 2026 – Septiembre 2029", inicio="2026-09", fin="2029-09",
        equipo=[("Dirección", [P("racker", "Director"), P("fernandez", "Codirector")]),
                ("Integrantes", [X("Gustavo José Croch"), X("Julián Gerardo Elsesser"), X("Ignacio Mova"),
                                 P("petrocelli")]),
                ("Estudiantes", [X("Valentín Giaccone"), X("David Ezequiel Ken"), X("Carla Sofía Ludovico"),
                                 X("Federico Sebastián Rizzo"), X("Priscila Redondo"), X("Jesús Ressia"),
                                 X("Pilar Tejeda")])],
        resumen=[
            "El presente proyecto se desarrolla en articulación con la Asociación Asperger Argentina, con el objetivo "
            "de mejorar el acceso a información confiable, actualizada y organizada sobre tratamientos, centros de "
            "atención, profesionales especializados y espacios adaptados para personas con Síndrome de Asperger.",
            "En la actualidad, gran parte de esta información se encuentra dispersa, desactualizada o de difícil "
            "acceso, lo que dificulta la toma de decisiones por parte de las personas dentro del espectro autista, sus "
            "familias y su entorno. En este contexto, el proyecto propone el diseño y desarrollo de una aplicación "
            "móvil que centralice y facilite el acceso a recursos relevantes, incorporando criterios de usabilidad, "
            "accesibilidad y organización de la información.",
            "La iniciativa será llevada adelante por un equipo de docentes y estudiantes de la Licenciatura en "
            "Sistemas de Información, en conjunto con la Asociación Asperger Argentina, que participará activamente en "
            "la definición de contenidos, validación de la información y orientación sobre las necesidades "
            "específicas de la población destinataria. De este modo, el proyecto articula el desarrollo tecnológico "
            "con el conocimiento especializado de la organización, garantizando la pertinencia y calidad de la "
            "información ofrecida.",
            "Se prevé una metodología de trabajo iterativa, con instancias de relevamiento, diseño, desarrollo y "
            "validación progresiva con usuarios, lo que permitirá ajustar la aplicación en función de su uso real. "
            "Asimismo, el proyecto constituye una instancia formativa para estudiantes, quienes podrán participar en "
            "un entorno de desarrollo aplicado a una problemática social concreta.",
            "Como resultado, se espera obtener una aplicación móvil funcional en su versión inicial, validada por la "
            "comunidad usuaria, con potencial de crecimiento y actualización continua. A mediano plazo, se aspira a "
            "consolidar una herramienta de referencia que contribuya a mejorar la accesibilidad a la información y a "
            "fortalecer los procesos de inclusión de personas con Síndrome de Asperger.",
        ],
        objetivo_general=(
            "Diseñar y desarrollar una aplicación móvil que facilite el acceso a información confiable, organizada y "
            "actualizada sobre recursos, servicios y orientaciones vinculadas al Trastorno del Espectro Autista (TEA), "
            "en articulación con la Asociación Asperger Argentina, con el propósito de mejorar la accesibilidad a la "
            "información y contribuir a la inclusión de las personas destinatarias."),
        objetivos_especificos=[
            "Relevar, en conjunto con la Asociación Asperger Argentina y sus profesionales, las necesidades de "
            "información de la población destinataria, así como las fuentes y tipos de contenidos a incorporar en la "
            "aplicación.",
            "Definir los requisitos funcionales y no funcionales de la aplicación móvil, considerando criterios de "
            "usabilidad, accesibilidad y organización de la información.",
            "Diseñar la arquitectura y la interfaz de la aplicación, priorizando una experiencia de usuario clara, "
            "simple y accesible.",
            "Desarrollar una versión inicial (MVP) de la aplicación móvil, incorporando funcionalidades de consulta y "
            "acceso a información relevante.",
            "Validar la aplicación mediante instancias de prueba con usuarios y con la Asociación Asperger Argentina, "
            "incluyendo la revisión de contenidos por parte de sus profesionales, a fin de realizar ajustes y mejoras.",
            "Generar instancias de documentación y transferencia que permitan la sostenibilidad y evolución futura de "
            "la aplicación.",
        ],
        metodologia_texto=[
            "La metodología de trabajo se organizará en etapas secuenciales y articuladas, combinando un enfoque de "
            "desarrollo iterativo con instancias de relevamiento y validación en conjunto con la Asociación Asperger "
            "Argentina.",
            "En una primera etapa, se realizará el relevamiento de necesidades de la población destinataria, en "
            "articulación con la Asociación y sus profesionales, a fin de identificar los tipos de información, "
            "fuentes relevantes y criterios de validación de contenidos. Este proceso incluirá reuniones de trabajo y "
            "entrevistas con referentes de la organización.",
            "A partir de este relevamiento, se procederá a la definición de los requisitos funcionales y no "
            "funcionales de la aplicación, considerando aspectos vinculados a la usabilidad, accesibilidad y "
            "organización de la información. Sobre esta base, se desarrollará el diseño de la arquitectura del sistema "
            "y de la interfaz de usuario.",
            "El desarrollo de la aplicación se llevará adelante de manera iterativa, mediante ciclos de construcción, "
            "prueba y ajuste, lo que permitirá incorporar mejoras progresivas en función del feedback recibido. Este "
            "enfoque favorecerá la adaptación de la herramienta a las necesidades reales de los usuarios.",
            "Asimismo, se prevén instancias de validación con la Asociación Asperger Argentina, incluyendo la revisión "
            "de contenidos por parte de sus profesionales y pruebas de uso orientadas a evaluar la funcionalidad y la "
            "accesibilidad de la aplicación.",
            "Finalmente, se contemplan actividades de documentación y transferencia, con el objetivo de garantizar la "
            "sostenibilidad del proyecto y facilitar su evolución futura. La metodología propuesta articula el trabajo "
            "técnico con la participación de la organización, promoviendo un proceso de desarrollo orientado al "
            "contexto y a las necesidades de la comunidad.",
        ],
    ),
    dict(
        slug="sistema-informacion-ambiental-ia", tipo="extension", vigente=True,
        titulo="Sistema de Información Ambiental Integrada de Luján. Versión 3.0: actualización de interfaces, "
               "conexión con nuevas fuentes externas e implementación de funcionalidades basadas en inteligencia "
               "artificial",
        fuente="DISPCD-CS 219/2026 (aval, director, codirector e integrantes; corpus de rag-unlu) y RESHCS 681/2026 "
               "(aprobación, anexo II: duración 3 años, sin financiamiento solicitado; portal SUDOCU)",
        convocatoria="Convocatoria Anual UNLu 2026 a Proyectos de Extensión (Disposición DSECEXT 6/2026)",
        resolucion="Resolución RESHCS 681/2026 (aval: Disposición DISPCD-CS 219/2026)",
        institucion="Universidad Nacional de Luján (Departamento de Ciencias Sociales)",
        vigencia="3 años (aprobado en noviembre de 2026)", inicio="2026-11",
        lineas=["imagenes"],
        equipo=[("Dirección", [P("lanson", "Director"), P("fernandez", "Codirector")]),
                ("Integrantes", [X("Alicia N. Iglesias"), X("Adriana Rosenfeld"), X("Marcelo Claudio Mojica"),
                                 X("Guillermo Ruben Cherencio"), X("Leonardo Di Franco"), X("Mario Gerardo Perello"),
                                 X("Kevin Neiel Monti"), X("Delfina Belén Villarreal"),
                                 X("Gabriela Alejandra Macchiarulo"), X("Mateo Cadenazzo"),
                                 X("Mauricio Dominguez Provenzano"), X("Rocío Camila Nieto"), X("Matías Costante")])],
        enlaces=[("Sistema de Información Ambiental Integrada de Luján", "https://siai-lujan.unlu.edu.ar/")],
    ),
    dict(
        slug="clasificacion-correos", tipo="investigacion", vigente=False,
        titulo="Clasificación Automática de Correos Electrónicos",
        fuente="Texto: plan de trabajo presentado (Drive). Repositorio github.com/jumafernandez/clasificacion_correos "
               "(README: disposición, integrantes y vigencia); tipo de proyecto, de la ventana de la portada",
        convocatoria="Proyecto Interno de Inicio a la Investigación (PI4) del Departamento de Ciencias Básicas",
        resolucion="Disposición CDD-CB 86/2020",
        institucion=UNLU,
        vigencia="Agosto 2020 – Diciembre 2022", inicio="2020-08", fin="2022-12",
        lineas=["lenguaje"],
        equipo=[("Dirección", [P("fernandez", "Director")]),
                ("Integrantes", [P("errecalde", inst=UNSL), X("Nicolás Cavasín"), X("Agustín Rodriguez"),
                                 X("Maximiliano Lulic")])],
        resumen=[
            "El correo electrónico es una de las herramientas de comunicación más utilizadas en la actualidad, "
            "habiendo desplazado a los canales clásicos de comunicación debido a su alta eficiencia, bajo costo y "
            "compatibilidad con diferentes formatos de información.",
            "En el último tiempo, con el objetivo de mejorar su uso y aprovechar a los correos electrónicos como "
            "fuente de conocimiento, se han aplicado diversas técnicas de minería de datos a este tipo de "
            "información, entendiendo a la minería de datos como una etapa del proceso de descubrimiento de "
            "conocimiento que consiste en aplicar algoritmos de análisis y descubrimiento de datos que producen una "
            "enumeración particular de patrones (o modelos) sobre los datos. En este sentido, existe un área "
            "particular de la minería de datos, denominada minería de textos, donde el conocimiento es generado a "
            "partir de la adopción de bases de datos exclusivamente textuales como fuentes de datos.",
            "Estas técnicas de análisis de texto se enfrentan a problemáticas muy complejas debido principalmente a "
            "la dificultad del análisis del lenguaje natural, producto de la ambigüedad, como así también a los "
            "relativamente escasos materiales de entrenamiento y a la capacidad de cómputo necesaria para ejecutar "
            "determinados algoritmos muy demandantes en recursos de hardware.",
            "A su vez, el correo electrónico como fuente de datos posee un conjunto de características particulares "
            "respecto de otros elementos de texto que hace que existan diferencias y problemáticas particulares "
            "entre la minería de textos tradicional y la minería de correos electrónicos, conocida como email "
            "mining.",
            "En este contexto, se ha aplicado email mining con diferentes objetivos como la detección de correo "
            "electrónico no deseado, la categorización de correo electrónico, el análisis mediante visualizaciones, "
            "análisis de contactos y de propiedades de red.",
            "En este proyecto se propone estudiar y analizar el conocimiento existente sobre técnicas de minería de "
            "textos aplicadas a la clasificación automática de textos, particularmente de correos electrónicos, y "
            "generar técnicas y modelos que aborden problemas concretos.",
        ],
        objetivo_general=(
            "El objetivo general de este proyecto consiste en estudiar y analizar el conocimiento existente sobre "
            "técnicas de Minería de Textos aplicadas a la clasificación automática de textos, particularmente de "
            "correos electrónicos y generar modelos que aborden problemas concretos."),
        objetivos_especificos=[
            "Sistematizar el conocimiento existente sobre técnicas de Minería de Textos aplicadas a la "
            "clasificación automática de textos.",
            "Analizar las tareas que intervienen en el preprocesamiento de texto e identificar aquellas que "
            "permitan la mejor representación de los correos electrónicos para su clasificación automática, "
            "incorporando atributos estáticos y dinámicos a los corpus de conocimiento.",
            "Desarrollar, evaluar, validar y comparar modelos para la clasificación y respuesta automática de los "
            "correos electrónicos a través de técnicas de clasificación del área de Minería de Textos.",
            "Diseñar un proceso general para el tratamiento y clasificación automática de correos electrónicos, "
            "intentando categorizar esta problemática dentro de la disciplina general de Minería de Textos, la cual "
            "abarca las características y particularidades que se originan en esta forma de comunicación.",
            "Aplicar el proceso general diseñado a casos concretos que permitan resolver problemáticas reales.",
        ],
        objetivos_cierre=[
            "En términos de casos concretos, se propone procesar 24700 correos electrónicos con consultas "
            "académicas que los estudiantes de la Universidad Nacional de Luján formulan, mediante correo "
            "electrónico, a través del Sistema de Gestión Web y sus respectivas respuestas, asegurando la calidad "
            "de los datos y etiquetando, a partir de especialistas en el dominio, un subconjunto de los mismos con "
            "las temáticas que abordan. Utilizando esa base de conocimiento, en este trabajo se aborda el desafío "
            "de generar un modelo, en el marco de la disciplina de minería de textos –más específicamente email "
            "mining– para clasificar cuál es el tema de cada consulta realizada en función del contenido de los "
            "mensajes enviados.",
        ],
        metodologia_texto=[
            "La investigación propuesta tiene un balance teórico y experimental, donde se complementa el modelado y "
            "análisis con el desarrollo y pruebas empíricas de algoritmos y métodos. Por otro lado, hay un "
            "componente importante de desarrollo de aplicaciones concretas que presenten las soluciones a las "
            "situaciones reales.",
            "Como primera actividad, se pretende comprender en profundidad la problemática a abordar ya que –de "
            "acuerdo al estado del arte– hay múltiples preguntas abiertas dentro del dominio, con diferentes "
            "relaciones entre las distintas variables de interés. Luego, se trabajará sobre la adaptación de "
            "técnicas de clasificación para ser aplicadas a correos electrónicos específicamente, ya que, como se "
            "describió, éstos poseen características especiales y, a continuación, se espera desarrollar un proceso "
            "general para este tipo de proyectos de clasificación de correos electrónicos con carácter general.",
            "Específicamente, este trabajo complementa un relevamiento bibliográfico clásico respecto del estado "
            "del arte de la minería de textos, fundamentalmente aquella que aborde la clasificación de correos "
            "electrónicos, con un abordaje experimental para la construcción de modelos de clasificación de correos "
            "en torno a temas específicos.",
            "En este sentido, una de las ideas fuerza de este trabajo es el desarrollo de un modelo concreto que "
            "sea capaz de categorizar los correos de los estudiantes de la Universidad Nacional de Luján en torno a "
            "los distintos temas de consulta que ellos realizan.",
        ],
        resultados_texto=[
            "Los aportes directos de este proyecto están relacionados con la integración de algoritmos de "
            "aprendizaje automático para la clasificación automática de correos electrónicos, a efectos de "
            "construir aplicaciones específicas.",
            "Específicamente, se espera:",
        ],
        resultados=[
            "Evaluar alternativas de pre-procesamiento de correos electrónicos y enriquecimiento de la "
            "representación de los mismos.",
            "Evaluar nuevas técnicas de aprendizaje automático que permitan mejorar la precisión en problemas de "
            "clasificación de correos electrónicos.",
            "Desarrollar un proceso general de aprendizaje automático para la categorización de correos "
            "electrónicos.",
            "Generar modelos que permitan clasificar correos electrónicos relacionados con casos concretos de "
            "acuerdo a los tópicos de los mismos.",
        ],
        resultados_cierre=[
            "Complementariamente, su transferencia a la sociedad para resolver problemas del mundo real resulta de "
            "alto interés. Las herramientas a desarrollar pueden ser aplicadas a espacios tanto académicos como "
            "comerciales con lo que hay una oportunidad concreta de transferencia al sector público y privado.",
        ],
        enlaces=[("Repositorio del proyecto", "https://github.com/jumafernandez/clasificacion_correos"),
                 ("Disposición CDD-CB 86/2020", "https://resoluciones.unlu.edu.ar/documento.frame.php?cod=106707")],
    ),
    dict(
        slug="abandono-unlu", tipo="investigacion", vigente=False,
        titulo="Descubrimiento de patrones de comportamiento vinculados al abandono en la Universidad Nacional de "
               "Luján mediante la aplicación de técnicas de aprendizaje automático",
        fuente="Texto y objetivos: presentación del proyecto en el WICC 2023 (publicaciones/pdf/abandono-unlu-"
               "wicc2023.pdf). Datos formales: DISPCD-CB 166/2024 y nota de creación del LICDIA; equipo, de la "
               "ventana de la portada",
        convocatoria="Proyectos de Investigación Institucionales Subsidiados del Departamento de Ciencias Básicas "
                     "(PI²+), Categoría A, convocatoria 2022",
        resolucion="Disposición DISPPCD-CB 27/2023, ratificada por Disposición DISPCD-CB 71/2023",
        institucion=UNLU,
        vigencia="Enero 2023 – Enero 2025", inicio="2023-01", fin="2025-01",
        ficha_extra=[("Informe parcial", "Aprobado (satisfactorio) por Disposición DISPCD-CB 166/2024")],
        lineas=["educacion"],
        equipo=[("Dirección", [P("oloriz", "Director"), P("delfino", "Codirector")]),
                ("Integrantes", [X("Mg. Ruben Baquel"), X("Lic. Sebastián Bertoglio"), X("Lic. Carla Martínez"),
                                 P("fernandez")])],
        resumen=[
            "El objetivo principal de este proyecto consiste en identificar comportamientos vinculados al abandono en "
            "el ámbito de la Universidad Nacional de Luján, así como también a nivel nacional, a efectos de generar "
            "modelos y acciones que permitan disminuir este fenómeno negativo a partir de la aplicación de técnicas y "
            "estrategias propias de aprendizaje automático.",
            "El estudio del abandono en la educación superior resulta un tema de relevancia dado el continuo debate "
            "que se propicia respecto de los recursos públicos que las naciones afectan a su sostenimiento, "
            "principalmente en Argentina, donde el subsistema de gestión pública abarca más del 75 % de la matrícula "
            "total del sistema. Las altas tasas de abandono ponen en tensión la política de gratuidad e ingreso "
            "irrestricto que se aplica históricamente y que es reconocido como uno de los medios para la movilidad "
            "social.",
            "La multicausalidad del fenómeno requiere de su estudio y análisis desde diferentes perspectivas así como "
            "de la definición de políticas académicas para tratar de disminuir el fracaso educativo en el nivel "
            "superior.",
            "Por su parte, en la actualidad, existen numerosas técnicas de ciencia de datos mediante las cuales es "
            "posible extraer conocimiento a partir de bases de datos, las cuales están siendo aplicadas a áreas muy "
            "disímiles. Estas técnicas permiten encontrar patrones que no podrían ser descubiertos mediante las "
            "técnicas convencionales de análisis de datos multivariantes.",
        ],
        objetivos_especificos=[
            "Identificar, mediante técnicas de ciencia de datos, en el conjunto de variables descriptoras, el "
            "subconjunto de variables relacionadas con comportamientos poblacionales en educación superior.",
            "Identificar patrones relacionados con causales de abandono y disminución en el rendimiento académico de "
            "estudiantes de la Universidad Nacional de Luján.",
            "Proponer una configuración ideal para la aplicación de las técnicas de ciencias de datos a este tipo de "
            "problemáticas.",
            "Desarrollar modelos que permitan modificar estos patrones de comportamiento poblacional vinculados al "
            "abandono a efectos de revertir estas situaciones.",
        ],
    ),
    dict(
        slug="sistema-informacion-ambiental", tipo="extension", vigente=False,
        titulo="Sistemas de Información Ambiental Integrada para la gestión pública del Partido de Luján. 2da parte: "
               "integración con una base de datos espaciales",
        fuente="Texto: formulario de presentación (Proyecto de Extensión, Google Docs en Drive). Ventana de la "
               "portada; prórroga, RESHCS 240/2025; informe de avance, DISPCD-CS 252/2026 y RESHCS 399/2026; "
               "institución incorporada, RESHCS 649/2026 (portal SUDOCU); pasante, sección Equipo de la portada",
        convocatoria="Convocatoria General UNLu 2023 a Proyectos de Extensión",
        resolucion="Resolución RESHCS 752/23 (aval: Disposición CDD-CS 149/2023)",
        institucion="Universidad Nacional de Luján (Departamento de Ciencias Sociales)",
        articulacion="Municipio de Luján y Escuela de Educación Secundaria Instituto “Nuestra Señora de Luján” "
                     "(incorporada por Resolución RESHCS 649/2026)",
        vigencia="Octubre 2023 – Octubre 2026", inicio="2023-10", fin="2026-10",
        ficha_extra=[("Prórroga", "Hasta el 19 de octubre de 2026 (Resolución RESHCS 240/25)"),
                     ("Informe de avance", "Períodos 2023-2024 y 2024-2025, aprobado por Resolución RESHCS 399/2026")],
        lineas=["imagenes"],
        equipo=[("Dirección", [P("lanson", "Director"), P("fernandez", "Codirector")]),
                ("Pasantes", [P("marchetti")])],
        resumen=[
            "El proyecto propone dar continuidad al proyecto Sistemas de Información Ambiental Integrada para la "
            "gestión pública del Partido de Luján (ejecutado entre 2019 y 2022, el cual se vio fuertemente "
            "restringido por el impacto personal, institucional y social de la pandemia de covid-19) y avanzar en "
            "su integración con una base de datos espaciales que sustente la cartografía.",
            "De esta manera, el proyecto propone continuar atendiendo la carencia de herramientas de gestión "
            "pública para el desarrollo sustentable de escala local identificada y, como respuesta de extensión de "
            "la UNLu orientada a dicha problemática, propone avanzar en la implementación de una solución "
            "tecnológica que, además del sistema disponible en tanto repositorio de información ambiental, disponga "
            "de una base de datos espaciales sobre la que se puedan desplegar herramientas de integración de "
            "información ambiental orientadas a la gestión ambiental pública de utilidad para el departamento "
            "ejecutivo municipal. Una base de datos espaciales que, diseñadas para su uso en la gestión pública, "
            "permitan instancias de publicación de mapas integrables en el sistema a los fines de evaluar y "
            "analizar la información ambiental disponible desde diferentes perspectivas propias de lo técnicamente "
            "requerido en tales ámbitos gubernamentales.",
            "El desarrollo propuesto surge del diseño teórico-metodológico elaborado en la tesis doctoral del "
            "candidato a director del proyecto, y es continuidad del proyecto ejecutado entre 2019 y 2022. Así, el "
            "Sistema de Información Ambiental Integrada (SIAI) se propone como herramienta apta para su uso en la "
            "gobernanza ambiental del Partido de Luján por parte de su contraparte, el Departamento Ejecutivo "
            "Municipal, al tiempo que resulta un aporte para estudiantes, docentes, investigadores y extensionistas "
            "interesados en el Partido de Luján, profesionales, referentes sociales y residentes locales "
            "interesados en la temática a escala local y de la cuenca del río Luján, así como también para la "
            "comunidad en general como resultado de su utilización en el Partido de Luján o su consulta desde otros "
            "partidos cercanos.",
        ],
        objetivo_general=[
            "Como continuidad del proyecto de extensión “Sistemas de Información Ambiental Integrada para la "
            "gestión pública del Partido de Luján”, dirigido por el Dr. Daniel Lanson y ejecutado entre 2019 y "
            "2022, el proyecto retoma sus fundamentos y resultados (Sistema de Información Ambiental Integrada de "
            "Luján: https://siai-lujan.unlu.edu.ar) para avanzar con el desarrollo e integración de herramientas "
            "útiles para la gestión pública municipal llevada a cabo por el Departamento Ejecutivo.",
            "En este sentido, el objetivo de este proyecto (2da parte) es integrar al SIAI con una base de datos "
            "espaciales diseñada, desarrollada e implementada como herramienta útil para la gestión pública local "
            "llevada a cabo por el Departamento Ejecutivo en dos niveles: la mejora de la eficiencia en la gestión "
            "de información geográfica y la generación de instancias para su publicación que aporten a la "
            "transparencia de los datos públicos (portal de datos abiertos y su integración al SIAI).",
        ],
        objetivos_especificos=[
            "Mantener disponible y accesible el SIAI.",
            "Diseñar, desarrollar e integrar una base de datos espaciales entendida como herramientas para la "
            "gestión pública de escala local.",
            "Actualizar y revisar los contenidos del SIAI con la participación de docentes e investigadores de la "
            "UNLu, actores territoriales, asociaciones profesionales, referentes sociales con trayectorias en cada "
            "materia y vecinas/os particulares del partido de Luján (continuidad).",
            "Transferir dicha experiencia de aplicación del SIAI mediante una publicación que testimonie su poder "
            "de replicación en otras unidades administrativas de escala local (Municipios Partidos de la provincia "
            "de Buenos Aires y aun de otras provincias).",
        ],
        metodologia_texto=[
            "El proyecto se organiza en torno a dos ejes de trabajo: el sistema con sus contenidos y la base de "
            "datos espaciales. En relación al primer eje, se dará continuidad al trabajo que se llevó a cabo en la "
            "primera parte (SIAI con sus contenidos), reforzando la participación en la co-producción de contenidos "
            "mediante actividades que no se pudieron desarrollar por las limitaciones impuestas por la pandemia.",
            "En relación al segundo eje, se realizarán reuniones con las áreas municipales usuarias/generadoras de "
            "datos espaciales para el diseño de la base de datos y su posterior desarrollo y despliegue en un "
            "ambiente controlado del CIDETIC, de cara a una integración con el portal de datos abiertos municipal y "
            "el SIAI. Este desarrollo se realizará con un modelo de diseño en espiral e incremental, buscando sumar "
            "funcionalidades en la medida que se vayan validando las disponibles.",
        ],
        secciones=[dict(id="informe", titulo="Informe de avance", html=(
            "<blockquote><p>"
            "El informe presentado, correspondiente a los períodos 2023-2024 y 2024-2025, detalla los avances "
            "alcanzados en el diseño e implementación de una base de datos, el fortalecimiento de capacidades "
            "técnicas en articulación con el Municipio de Luján y la actualización integral del sistema y sus "
            "contenidos."
            "</p><footer>Disposición DISPCD-CS 252/2026</footer></blockquote>"))],
        enlaces=[("Sistema de Información Ambiental Integrada de Luján", "https://siai-lujan.unlu.edu.ar/")],
    ),
    dict(
        slug="base-datos-espaciales-lujan", tipo="transferencia", vigente=False,
        titulo="Base de datos espaciales del Municipio de Luján",
        fuente="Texto y visor: página /fitba-13c/ del sitio. Objetivos, etapas, dirección e inicio: informe técnico "
               "de avance del 04/09/2024 (Anexo B, Drive). Datos formales: nota de creación del LICDIA y formulario "
               "CIC (Drive)",
        convocatoria="Fondo de Innovación Tecnológica de Buenos Aires (FITBA) 2023, línea temática Gobiernos "
                     "locales, proyecto 13C",
        resolucion_rotulo="Acto administrativo",
        resolucion="RESO-2023-506-GDEBA-MPCEITGP",
        institucion="Universidad Nacional de Luján (institución beneficiaria)",
        articulacion="Municipio de Luján (adoptante)",
        vigencia="2023 – 2024", inicio="2023", fin="2024",
        ficha_extra=[("Código", "FITBA-13C"), ("Inicio efectivo", "26 de enero de 2024")],
        lineas=["imagenes"],
        equipo=[("Dirección", [P("fernandez", "Director")]),
                ("Integrantes", [P("lanson"), P("gallozo")])],
        resumen_rotulo="El proyecto",
        resumen=[
            "Diseño e implementación de una Base de datos espaciales con PostgreSQL + PostGIS para el soporte a la "
            "operatoria en diferentes áreas del Municipio de Luján y un visor de mapas con Geoserver + Leaflet para "
            "el despliegue y visualización interactiva de la información.",
        ],
        objetivos_texto=[
            "El proyecto se propone desarrollar e integrar múltiples herramientas existentes para desarrollar una "
            "solución tecnológica a medida del Municipio de Luján: una base de datos espaciales disponible para su "
            "uso en los diferentes procedimientos de la gestión pública municipal.",
            "Dicha base de datos espacial tiene como requerimiento principal la posibilidad de:",
        ],
        objetivos_lista=[
            "Consultar sus datos por parte de los usuarios a través de las herramientas que permitan realizar las "
            "tareas requeridas por los procedimientos de cada área;",
            "Editar los datos por parte de los usuarios habilitados para ello (responsables de los mismos)",
            "Publicar los datos ordenados en el portal de datos abiertos, con protocolo de consulta estandarizado "
            "para el uso de terceros (API).",
        ],
        metodologia_rotulo="Etapas del proyecto", metodologia_ordenada=True,
        metodologia=[
            "Relevamiento de requisitos puntuales para el desarrollo del sistema.",
            "Diseño y puesta en marcha en CIDETIC de la base de datos espaciales. (Tecnologías PostgreSQL y "
            "PostGIS, entre otras).",
            "Integración y personalización de soluciones referentes a SIG pre-existentes. (Tecnologías QGIS, "
            "GeoServer, Leaflet, CMS, OpenLayers, entre otras).",
            "Pruebas y puesta a punto del software en CIDETIC.",
            "Instalación en la infraestructura municipal.",
            "Capacitación al personal del Municipio que utilizará el sistema.",
            "Adaptación del software en función de potenciales requisitos tardíos que pudieran surgir en las "
            "capacitaciones.",
        ],
        secciones=[dict(id="visor", titulo="Visor de mapas", html=(
            '<div class="pr-embed pr-embed-mapa"><iframe src="https://visor-mapas-lujan-89eed1.gitlab.io/" '
            'title="Visor de mapas del Municipio de Luján" loading="lazy"></iframe></div>'))],
    ),
    dict(
        slug="ipc", tipo="transferencia", vigente=False,
        titulo="Desarrollo de un sistema para la obtención automática de datos para el Índice de Precios al "
               "Consumidor de la Provincia de Buenos Aires",
        fuente="Texto: presentación a la convocatoria (IPC-Sadosky_Final DPE.docx, Drive). Video y capturas: página "
               "/ipc/ del sitio. Datos formales: nota de creación del LICDIA y formulario CIC (Drive)",
        convocatoria="Línea Soluciones Innovadoras para desafíos de software, Edición 2023, del Ministerio de "
                     "Ciencia, Tecnología e Innovación de la Nación y la Fundación Dr. Manuel Sadosky",
        articulacion="Dirección Provincial de Estadística de la Provincia de Buenos Aires y Universidad Nacional de "
                     "San Luis (presentación conjunta)",
        vigencia="Enero 2024 – Enero 2025", inicio="2024-01", fin="2025-01",
        equipo=[("Grupo de I+D", [P("errecalde", inst=UNSL), P("cagnina", inst=UNSL), P("fernandez")]),
                ("Dirección Provincial de Estadística", [X("Hugo Arce"), X("Nahuel Bargas"), X("Marcos Bosnic")])],
        resumen_rotulo="Relevancia del IPC",
        resumen=[
            "El Índice de Precios al Consumidor (IPC) mide la variación en el tiempo de los precios de bienes y "
            "servicios representativos del gasto de consumo de los hogares de una zona determinada, en comparación "
            "con los precios vigentes en el año base. De esta forma, la variación de este índice entre dos momentos "
            "en el tiempo constituye el índice de inflación para el territorio analizado.",
            "Esto es de suma importancia ya que permite analizar aspectos sociales relevantes que terminan "
            "impactando en la estabilidad económica del país, por ejemplo, el índice de pobreza o el nivel de poder "
            "adquisitivo. Las estadísticas que se obtienen del IPC contribuyen a la detección rápida y sencilla de "
            "las variaciones en los costos de productos y servicios. Además, es de gran ayuda para estimar el "
            "consumo y la calidad de vida de los ciudadanos. Por medio del IPC se logran realizar mediciones "
            "geográficas sobre las zonas del país/provincia/ciudad más y menos costosas. También aporta información "
            "valiosa para revisar las cláusulas salariales y así asegurar una vida digna a todos los ciudadanos.",
        ],
        objetivo_general=(
            "El objetivo general de este proyecto es desarrollar una herramienta de software que permita obtener "
            "automáticamente más y mejores datos a partir del relevamiento automático de los precios de la canasta "
            "seleccionada publicados en internet a efectos de contar con valores actualizados en todo momento para "
            "el cálculo del Índice de Precios al Consumidor de la Provincia de Buenos Aires, lo cual permitirá "
            "enriquecer de manera sustancial el indicador, mejorando la calidad y cantidad de datos utilizados para "
            "su cálculo."),
        objetivos_especificos=[
            "Relevar e identificar los sitios web de grandes cadenas de comercialización, así como pequeños y "
            "medianos comercios de distintas áreas de la provincia de Buenos Aires, que publiquen precios de los "
            "artículos que componen la canasta del IPC-PBA. Seleccionar un subconjunto representativo de los mismos "
            "que conformarán la muestra de informantes que serán relevados periódicamente por el sistema.",
            "Desarrollar piezas de software que permitan recopilar e integrar los productos de la canasta, sus "
            "respectivos atributos (marca, modelo, gramaje, entre otros) así como sus precios. Desarrollar "
            "controles de calidad, normalización, consistencia y actualización de dichos datos. Teniendo en cuenta "
            "la finalidad última de que este proceso sea sostenible en el tiempo.",
            "Diseñar y consolidar una base de datos centralizada con todos los orígenes de datos que permita "
            "realizar diferentes análisis de los datos disponibles.",
            "De forma complementaria, desarrollar una pieza de software que permita un monitoreo periódico de la "
            "web, reconociendo diferentes oferentes de productos de la canasta a efectos de robustecer los orígenes "
            "de datos disponibles.",
            "Entrenar modelos de aprendizaje automático con el objetivo de descubrir patrones de comportamiento de "
            "los datos disponibles tales como análisis de tendencias generales y particulares de los precios, "
            "cambio de presentación/formato de los productos de la canasta, disponibilidad/faltantes de productos, "
            "etc.",
        ],
        secciones=[
            dict(id="diagnostico", titulo="Diagnóstico que justifica el proyecto", html=(
                "<p>En la actualidad, los relevamientos de precios necesarios para el cálculo del IPC-PBA, se "
                "realizan, en su gran mayoría, de forma presencial. A tal fin, equipos de encuestadores recorren "
                "mensualmente comercios/locales de informantes -previamente seleccionados con criterios "
                "estadísticos- para recopilar la información de precios. Por otra parte, se utilizan también "
                "precios publicados en internet correspondientes a distintos bienes y servicios especiales "
                "(paquetes turísticos, por ejemplo), que se relevan manualmente y/o por otras vías, desde distintas "
                "estaciones de trabajo.</p>"
                "<p>La metodología utilizada es cada vez más compleja de llevar a cabo, por las distancias que debe "
                "recorrer cada relevador hasta llegar a los locales informantes, la no respuesta de los "
                "comerciantes y, sobretodo, el tiempo que demanda completar los formularios de forma manual (el "
                "tiempo promedio que le conlleva a un encuestador relevar los precios en un super/hipermercado es "
                "de 3 hs). Si bien sigue dando resultados satisfactorios, se considera que implementando este "
                "proyecto se podría mejorar radicalmente la calidad, cantidad y representatividad de los datos "
                "utilizados en el cálculo del IPC-PBA.</p>"
                "<p>Actualmente el relevamiento para el estudio del IPC-PBA se hace de manera manual y el desarrollo "
                "de este proyecto permitiría complementar la información recolectada presencialmente con la que se "
                "obtenga automáticamente. Así, al menos inicialmente, no está previsto que esta reingeniería del "
                "proceso reemplace la metodología aplicada actualmente, sino que la complementaría para robustecer "
                "el operativo, sobre todo teniendo en cuenta que se estima que para 2025 el comercio electrónico "
                "representará al 15% de las ventas totales en Argentina.</p>")),
            dict(id="utilidad", titulo="Utilidad del sistema", html=(
                '<div class="pr-embed pr-embed-video"><iframe src="https://www.youtube.com/embed/yi8zIPffS4Q" '
                'title="Utilidad del sistema (video)" allow="accelerometer; autoplay; clipboard-write; '
                'encrypted-media; gyroscope; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>')),
            dict(id="capturas", titulo="Vista desde dentro del sistema", html=(
                '<div class="pr-galeria">' + "".join(
                    f'<a href="/assets/img/ipc-fotos/{n}.jpg" target="_blank" rel="noopener"><picture>'
                    f'<source srcset="/assets/img/ipc-fotos/{n}.webp" type="image/webp">'
                    f'<img src="/assets/img/ipc-fotos/{n}.jpg" alt="Captura {n} del sistema" loading="lazy"></picture></a>'
                    for n in range(1, 7)) + "</div>")),
        ],
    ),
    dict(
        slug="ensenanza-programacion", tipo="extension", vigente=False,
        titulo="Enseñanza de programación en escuelas secundarias de la zona de influencia de la Universidad "
               "Nacional de Luján",
        fuente="Texto e integrantes: formulario de presentación (Drive). Cursos: página /proyecto-enseñanza/ del sitio. "
               "Datos formales: RESHCS 752/23 (Drive) y DISPCD-CB 354/2025 (corpus de rag-unlu); pasantes, sección "
               "Equipo de la portada",
        convocatoria="Convocatoria General UNLu 2023 a Proyectos de Extensión",
        resolucion="Resolución RESHCS 752/23 (aval: Disposición DISPCD-CB 193/23)",
        institucion=UNLU,
        articulacion="E.E.S.T. N°1 (Chivilcoy), E.E.S.T. N°1 (Luján) y E.E.S. N°7 (Luján)",
        vigencia="Octubre 2023 – Octubre 2026", inicio="2023-10", fin="2026-10",
        ficha_extra=[("Informe de avance", "Avalado por Disposición DISPCD-CB 354/2025")],
        lineas=["educacion"],
        equipo=[("Dirección", [P("fernandez", "Director"), P("matuk", "Codirectora")]),
                ("Integrantes", [X("Gustavo Croch"), X("Adriana Nanini"), X("Costanza Campagnon"), X("Mario Quiroga"),
                                 X("Matías Rodríguez"), X("Nicolás Onofrio"), X("Franco Chappe"),
                                 X("Marcos Di Matteo"), X("Agustín Rodriguez"), X("Federico Sebastian Rizzo"),
                                 X("Simón Elías Terrizzano Rodriguez"), X("Pablo Maximiliano Dominguez"),
                                 X("Andres Saavedra"), X("Romina Sol Ortiz Correa"), X("Blas Martín Andrade"),
                                 X("Mateo Gabriel Gomez")]),
                ("Pasantes", [P("romero_ap"), P("santillan")])],
        resumen=[
            "En los últimos años, el avance de la informática ha transformado muchos aspectos de la vida cotidiana, "
            "desde la forma en que nos comunicamos y nos relacionamos, hasta la manera en que trabajamos, "
            "estudiamos y nos entretenemos. A su vez, este avance ha generado cambios significativos en los "
            "procesos productivos, los sistemas de comunicación, la medicina, la educación, el transporte, la "
            "cultura y muchos otros ámbitos de la vida.",
            "En este contexto, la enseñanza de la programación en las escuelas se ha vuelto fundamental para formar "
            "ciudadanos más preparados y competentes en el uso y aplicación de las herramientas digitales, dado que "
            "además la programación no sólo desarrolla habilidades específicas como la resolución de problemas y la "
            "lógica computacional, sino que también promueve el pensamiento crítico, la creatividad y la "
            "innovación.",
            "La incorporación de la enseñanza de la programación en la educación secundaria es esencial para que "
            "los estudiantes estén preparados para enfrentar los desafíos del mundo digital y tecnológico en el que "
            "vivimos. Estas competencias les permitirán participar activamente en la creación y el desarrollo de "
            "nuevas tecnologías, y así contribuir al desarrollo y crecimiento de la sociedad.",
            "En nuestro país, el Consejo Federal de Educación declaró en agosto de 2015 el aprendizaje de la "
            "programación como una herramienta de “importancia estratégica para el sistema educativo argentino”, "
            "que será enseñada durante el ciclo de escolaridad obligatoria en todas las escuelas de la Argentina "
            "(Resolución CFE Nº263/15).",
            "Luego el Ministerio de Educación de la Nación elaboró en el año 2018 el NAP (Núcleo de Aprendizajes "
            "Prioritarios) Educación Digital, Programación y Robótica, el cual establece los aprendizajes "
            "prioritarios en esas áreas para la educación obligatoria. Este documento tiene como objetivo guiar a "
            "los docentes en la enseñanza de la programación y la robótica en las escuelas, estableciendo los "
            "aprendizajes prioritarios que deben alcanzar los estudiantes de acuerdo a su nivel educativo. También "
            "se busca fomentar el desarrollo de habilidades y competencias relacionadas con el pensamiento "
            "computacional y la resolución de problemas.",
            "Es importante mencionar que el NAP no establece un currículum obligatorio, sino que propone una "
            "orientación para la enseñanza de la programación y la robótica, con el objetivo de promover una "
            "formación más integral de los estudiantes en relación a las tecnologías digitales.",
            "Desde este lugar, este proyecto se propone como objetivo general colaborar con la implementación de la "
            "enseñanza de la programación en el nivel secundario de escuelas ubicadas en la zona de influencia de "
            "la Carrera de Licenciatura en Sistemas de Información de la UNLu, generando contenidos y dictando "
            "talleres tanto a estudiantes como docentes.",
        ],
        objetivo_general=(
            "El objetivo general de este proyecto consiste en generar acciones vinculadas a la implementación de la "
            "enseñanza de la programación en el nivel secundario de escuelas ubicadas en la zona de influencia de "
            "la Carrera de Licenciatura en Sistemas de Información de la UNLu."),
        objetivos_especificos=[
            "Generar canales de vinculación, comunicación y reflexión entre el equipo del proyecto y directivos y "
            "docentes de las escuelas secundarias afectados a la enseñanza del área Tecnología o con interés en la "
            "misma.",
            "Diseñar y desarrollar contenidos textuales y audiovisuales para la enseñanza de la programación en "
            "articulación con los docentes del nivel secundario participantes del proyecto a efectos de ponerlos a "
            "disposición de los docentes de las escuelas secundarias de la zona de influencia.",
            "Desarrollar talleres y cursos extracurriculares dirigidos a los docentes vinculados a los espacios "
            "curriculares más relacionados a la enseñanza de la programación.",
            "Desarrollar talleres y cursos extracurriculares dirigidos a estudiantes del nivel secundario con el "
            "objetivo de incorporar contenidos relacionados a la programación en su enseñanza.",
        ],
        metodologia_texto=[
            "El proyecto plantea dos líneas de acción bien definidas: 1) la generación de un espacio de reflexión y "
            "definición de lineamientos de enseñanza entre el equipo del proyecto y los docentes y directivos de "
            "las escuelas secundarias y 2) el dictado de cursos y talleres para docentes y estudiantes. Por un "
            "lado, se propone definir un ámbito de reflexión común para directivos y docentes involucrados en la "
            "enseñanza del área Tecnología del diseño curricular para el nivel secundario a efectos de diseñar "
            "políticas y conceptualizaciones comunes. Para ello, se propondrán reuniones periódicas y la creación "
            "de un espacio virtual para el encuentro e intercambio de saberes, opiniones y experiencias.",
            "Por otro lado, se propone generar capacitaciones para docentes y estudiantes. Estos talleres se "
            "desarrollarán a partir de la aplicación de metodologías activas de enseñanza. Las situaciones de "
            "aprendizaje se diseñarán a través de la resolución de problemas. Se espera que las situaciones les "
            "permitan a los estudiantes apropiarse de los conceptos y adquirir la capacidad de aplicarlos en la "
            "resolución de problemas.",
            "La modalidad de cursado del taller será mixta, combinando encuentros presenciales y virtuales, con "
            "horas de trabajo sincrónicas y asincrónicas con un Entorno Virtual de Aprendizaje (EVA) como centro "
            "del ecosistema de enseñanza y aprendizaje.",
            "Se espera aprobar estos cursos y talleres como actividades formales del Departamento de Ciencias "
            "Básicas, a efectos de extender certificaciones a docentes y estudiantes que completen estas "
            "capacitaciones.",
            "A su vez, el material textual y audiovisual para las capacitaciones será diseñado, desarrollado y "
            "evaluado para que sea un material motivador y que permita adaptarse a distintas situaciones y ámbitos, "
            "de manera que luego puedan quedar a disposición en un repositorio abierto de libre acceso.",
        ],
        secciones=[dict(id="cursos", titulo="Cursos", html=(
            "<p>"
            "Proyecto de extensión de la Universidad Nacional de Luján, cuyo objetivo es la enseñanza de "
            "programación en escuelas secundarias de la zona de influencia de la Universidad Nacional de Luján, "
            "para lograr esto, se presentaron los siguientes cursos."
            "</p>"
            '<ul class="pr-cursos">'
            '<li><a href="/proyecto-enseñanza/ia/"><i class="fas fa-eye" aria-hidden="true"></i>'
            '<span>Introducción a la Inteligencia Artificial para el reconocimiento de imágenes</span></a></li>'
            '<li><a href="/proyecto-enseñanza/web/"><i class="fas fa-code" aria-hidden="true"></i>'
            '<span>Primeros pasos en programación Web: Formación para estudiantes</span></a></li>'
            '<li><a href="/proyecto-enseñanza/juego/"><i class="fas fa-gamepad" aria-hidden="true"></i>'
            '<span>Introducción a la programación de videojuegos</span></a></li>'
            '</ul>'))],
    ),
]

# Páginas viejas de proyectos que pasan a redirigir a /proyectos/<slug>/
REDIRECCIONES = {
    "LLM": "llm-nube",
    "ipc": "ipc",
    "fitba-13c": "base-datos-espaciales-lujan",
    "proyecto-enseñanza": "ensenanza-programacion",
}
