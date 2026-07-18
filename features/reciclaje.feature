# language: es
# Pruebas de aceptación (estilo Lab 15) — criterios del 11.10
Característica: Registro de reciclaje con gamificación
  Como estudiante de TECSUP
  Quiero registrar mis reciclajes con la cámara
  Para ganar puntos y conocer mi impacto ambiental

  Antecedentes:
    Dado que estoy autenticado como estudiante
    Y existe el material "PET" con contenedor "amarillo"

  Escenario: Reciclaje exitoso otorga XP e impacto
    Cuando acerco una botella a la cámara
    Y el sistema detecta "PET" con confianza mayor a 0.85
    Y confirmo que la deposité en el contenedor amarillo
    Entonces mi XP aumenta en al menos 10 puntos
    Y mi impacto de CO₂ evitado se incrementa
    Y mi mascota gana energía y queda "FELIZ"

  Escenario: Primer reciclaje desbloquea insignia
    Dado que nunca he reciclado
    Cuando registro mi primer reciclaje
    Entonces recibo la insignia "Primer reciclaje"
    Y una notificación visible lo confirma

  Escenario: Antiduplicado RN-03
    Dado que registré un "PET" hace 10 segundos
    Cuando intento registrar otro "PET"
    Entonces el sistema responde 409
    Y me informa cuántos segundos debo esperar

  Escenario: Mascota se degrada por inactividad
    Dado que no reciclo hace 7 días
    Cuando consulto mi mascota
    Entonces su estado es "ENFERMA"
    Y su energía nunca es negativa
