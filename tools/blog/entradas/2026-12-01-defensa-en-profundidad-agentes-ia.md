---
titulo: Defensa en profundidad para proteger los prompts de agentes de IA en la nube
fecha: 2026-12-01
autores: David Petrocelli, Juan Manuel Fernández
categoria: publicaciones
tema: ia
idioma: es
resumen: Se presentó en las JCC-BD&ET 2026 una arquitectura de cuatro capas que protege los prompts de sistema de agentes de IA desplegados en cuentas de nube de los clientes, sin depender de hardware especializado.
---

En los agentes basados en modelos de lenguaje, buena parte del comportamiento del sistema se define en el prompt de sistema, que por lo tanto constituye propiedad intelectual del proveedor. En los despliegues en la nube con varios clientes, sin embargo, el agente suele ejecutarse dentro de la cuenta del cliente por requisitos de residencia de datos. En ese escenario el prompt queda expuesto a los administradores de esa cuenta y, además, a ataques de extracción e inyección a través de la API pública.

El trabajo "A Defense-in-Depth Architecture for Protecting AI Agent Intellectual Property in Multi-Tenant Cloud Environments" aborda el problema como una cuestión de confianza entre dos dominios administrativos, el del proveedor y el del cliente. Se propone una arquitectura que compone cuatro capas en secuencia: entrega del prompt con autenticación criptográfica (HMAC con marca de tiempo y nonce), validación de las entradas alineada con el OWASP LLM Top 10, filtrado de las salidas con una marca de agua esteganográfica basada en caracteres Unicode de ancho cero y monitoreo centralizado en la cuenta del proveedor. El prompt nunca se almacena en la cuenta del cliente y solo se mantiene en la memoria del proceso durante la inferencia. La propuesta no requiere entornos de ejecución confiables (TEE) ni hardware especializado.

La arquitectura se validó con 63 pruebas de penetración en 12 categorías, que se superaron en su totalidad, y con un despliegue real entre dos cuentas de nube. En ese despliegue se bloquearon 38 de 42 ataques (90,5 %), sin falsos positivos sobre 23 consultas legítimas. Las consultas no bloqueadas corresponden a sondeos que no extraen contenido del prompt, y la menor tasa de detección se observó en los ataques de varios turnos, dado que la validación de entradas evalúa cada pedido por separado. La sobrecarga de latencia fue de 68,3 ms en el percentil 99, y el costo mensual de infraestructura de las capas de defensa se estimó entre 1,37 y 6,96 dólares según el proveedor de nube.

El trabajo, de David Petrocelli y Juan Manuel Fernández, se presentó en las XIV Jornadas de Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2026), realizadas en La Plata en junio de 2026. La implementación de referencia, definida como infraestructura como código, y un entorno local con LocalStack y Ollama para reproducir los experimentos sin cuentas de nube se encuentran disponibles en un repositorio público.

- [Trabajo completo (PDF)](/publicaciones/2026-defense-in-depth-jcc/defense-in-depth-jcc2026.pdf)
- [Implementación de referencia (GitHub)](https://github.com/dpetrocelli/defense-in-depth-agent-ip)
