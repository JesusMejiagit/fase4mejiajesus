
# FASE 4 - COMPONENTE PRACTICO
# Proyecto: Gestion de clientes, servicios y reservas - Software FJ
# Autor: JESUS DAVID MEJIA TORRES
# Grupo: 213023_120




from abc import ABC, abstractmethod
from datetime import datetime
import logging


# ============================================================
# 1. CONFIGURACION DE LOGS
# ============================================================
# El archivo eventos.log guarda errores y eventos importantes.
# Esto permite demostrar que el sistema no se detiene ante fallos.

logging.basicConfig(
    filename="eventos.log",
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    encoding="utf-8"
)


# ============================================================
# 2. EXCEPCIONES PERSONALIZADAS
# ============================================================
# Estas clases permiten controlar errores especificos del sistema.

class ExcepcionSoftwareFJ(Exception):
    """Excepcion base para el sistema Software FJ."""
    pass


class DatoClienteInvalido(ExcepcionSoftwareFJ):
    """Error cuando los datos del cliente no cumplen las reglas."""
    pass


class DatoServicioInvalido(ExcepcionSoftwareFJ):
    """Error cuando un servicio tiene datos incorrectos."""
    pass


class ServicioNoDisponible(ExcepcionSoftwareFJ):
    """Error cuando se intenta usar un servicio no disponible."""
    pass


class ReservaInvalida(ExcepcionSoftwareFJ):
    """Error cuando una reserva no puede realizarse."""
    pass


# ============================================================
# 3. CLASE ABSTRACTA GENERAL
# ============================================================
# Sirve como base para las entidades principales del programa.

class RegistroSistema(ABC):
    """Clase abstracta general para entidades del sistema."""

    def __init__(self, identificador):
        if identificador is None or str(identificador).strip() == "":
            raise ExcepcionSoftwareFJ("El identificador no puede estar vacio.")
        self._identificador = str(identificador).strip()

    @property
    def identificador(self):
        return self._identificador

    @abstractmethod
    def obtener_resumen(self):
        """Metodo obligatorio para mostrar informacion resumida."""
        pass


# ============================================================
# 4. CLASE CLIENTE
# ============================================================
# Se usa encapsulamiento para proteger y validar datos personales.

class Cliente(RegistroSistema):
    """Representa un cliente de Software FJ."""

    def __init__(self, identificador, nombre, documento, telefono, correo):
        super().__init__(identificador)
        self.__nombre = ""
        self.__documento = ""
        self.__telefono = ""
        self.__correo = ""

        # Se asignan mediante propiedades para aplicar validaciones.
        self.nombre = nombre
        self.documento = documento
        self.telefono = telefono
        self.correo = correo

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if valor is None or len(valor.strip()) < 4:
            raise DatoClienteInvalido("El nombre del cliente debe tener minimo 4 caracteres.")
        self.__nombre = valor.strip().title()

    @property
    def documento(self):
        return self.__documento

    @documento.setter
    def documento(self, valor):
        valor = str(valor).strip()
        if not valor.isdigit():
            raise DatoClienteInvalido("El documento solo debe contener numeros.")
        if len(valor) < 7:
            raise DatoClienteInvalido("El documento debe tener al menos 7 digitos.")
        self.__documento = valor

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        valor = str(valor).strip()
        if not valor.isdigit() or len(valor) < 7:
            raise DatoClienteInvalido("El telefono debe ser numerico y tener minimo 7 digitos.")
        self.__telefono = valor

    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, valor):
        valor = str(valor).strip().lower()
        if "@" not in valor or "." not in valor:
            raise DatoClienteInvalido("El correo electronico no tiene una estructura valida.")
        self.__correo = valor

    def obtener_resumen(self):
        return f"Cliente {self.identificador}: {self.__nombre} - Doc. {self.__documento} - {self.__correo}"


# ============================================================
# 5. CLASE ABSTRACTA SERVICIO
# ============================================================
# Define el comportamiento comun que deben tener todos los servicios.

class Servicio(RegistroSistema):
    """Clase abstracta para servicios ofrecidos por Software FJ."""

    def __init__(self, identificador, nombre_servicio, tarifa_base, activo=True):
        super().__init__(identificador)

        if nombre_servicio is None or len(nombre_servicio.strip()) < 5:
            raise DatoServicioInvalido("El nombre del servicio es demasiado corto.")

        if tarifa_base <= 0:
            raise DatoServicioInvalido("La tarifa base debe ser mayor que cero.")

        self._nombre_servicio = nombre_servicio.strip().title()
        self._tarifa_base = float(tarifa_base)
        self._activo = bool(activo)

    @property
    def nombre_servicio(self):
        return self._nombre_servicio

    @property
    def activo(self):
        return self._activo

    def activar(self):
        self._activo = True
        logging.info(f"SERVICIO_ACTIVADO | Codigo={self.identificador} | Servicio={self._nombre_servicio}")

    def desactivar(self):
        self._activo = False
        logging.warning(f"SERVICIO_DESACTIVADO | Codigo={self.identificador} | Servicio={self._nombre_servicio}")

    @abstractmethod
    def validar_duracion(self, duracion):
        """Cada servicio valida la duracion segun sus propias reglas."""
        pass

    @abstractmethod
    def calcular_valor(self, duracion, descuento=0.0, iva=0.19):
        """Calcula el valor total usando parametros opcionales."""
        pass

    @abstractmethod
    def detalle_servicio(self):
        """Describe el servicio especializado."""
        pass

    def obtener_resumen(self):
        estado = "Activo" if self._activo else "Inactivo"
        return f"Servicio {self.identificador}: {self._nombre_servicio} - Tarifa: ${self._tarifa_base:,.0f} - {estado}"


# ============================================================
# 6. SERVICIOS ESPECIALIZADOS
# ============================================================
# Estas clases aplican herencia y polimorfismo.

class ServicioSalaCapacitacion(Servicio):
    """Servicio para reservar una sala de capacitacion."""

    def __init__(self, identificador, nombre_servicio, tarifa_base, cupos, activo=True):
        super().__init__(identificador, nombre_servicio, tarifa_base, activo)
        if cupos <= 0:
            raise DatoServicioInvalido("La cantidad de cupos debe ser positiva.")
        self.cupos = int(cupos)

    def validar_duracion(self, duracion):
        if duracion <= 0:
            raise DatoServicioInvalido("La duracion de la sala debe ser mayor que cero.")
        if duracion > 10:
            raise DatoServicioInvalido("La sala no se puede reservar por mas de 10 horas.")

    def calcular_valor(self, duracion, descuento=0.0, iva=0.19):
        self.validar_duracion(duracion)
        subtotal = self._tarifa_base * duracion
        valor_descuento = subtotal * descuento
        total = (subtotal - valor_descuento) * (1 + iva)
        return total

    def detalle_servicio(self):
        return f"Sala de capacitacion con capacidad para {self.cupos} personas."


class ServicioEquipoAudiovisual(Servicio):
    """Servicio para alquilar equipos audiovisuales."""

    def __init__(self, identificador, nombre_servicio, tarifa_base, referencia_equipo, activo=True):
        super().__init__(identificador, nombre_servicio, tarifa_base, activo)
        if referencia_equipo is None or str(referencia_equipo).strip() == "":
            raise DatoServicioInvalido("La referencia del equipo no puede estar vacia.")
        self.referencia_equipo = str(referencia_equipo).strip()

    def validar_duracion(self, duracion):
        if duracion <= 0:
            raise DatoServicioInvalido("El alquiler debe tener una duracion positiva.")
        if duracion > 20:
            raise DatoServicioInvalido("El equipo no puede alquilarse por mas de 20 dias.")

    def calcular_valor(self, duracion, descuento=0.0, iva=0.19):
        self.validar_duracion(duracion)
        subtotal = self._tarifa_base * duracion
        total = subtotal - (subtotal * descuento)
        total = total + (total * iva)
        return total

    def detalle_servicio(self):
        return f"Alquiler de equipo audiovisual referencia {self.referencia_equipo}."


class ServicioConsultoriaTecnica(Servicio):
    """Servicio para asesorias o consultorias especializadas."""

    def __init__(self, identificador, nombre_servicio, tarifa_base, especialidad, activo=True):
        super().__init__(identificador, nombre_servicio, tarifa_base, activo)
        if especialidad is None or len(especialidad.strip()) < 3:
            raise DatoServicioInvalido("La especialidad de la consultoria no es valida.")
        self.especialidad = especialidad.strip().title()

    def validar_duracion(self, duracion):
        if duracion <= 0:
            raise DatoServicioInvalido("La consultoria debe tener una duracion mayor que cero.")
        if duracion > 5:
            raise DatoServicioInvalido("La consultoria no puede superar 5 horas por sesion.")

    def calcular_valor(self, duracion, descuento=0.0, iva=0.19):
        self.validar_duracion(duracion)
        subtotal = self._tarifa_base * duracion
        subtotal = subtotal - (subtotal * descuento)
        return subtotal + (subtotal * iva)

    def detalle_servicio(self):
        return f"Consultoria tecnica en {self.especialidad}."


# ============================================================
# 7. CLASE RESERVA
# ============================================================
# Relaciona un cliente con un servicio y controla su estado.

class Reserva(RegistroSistema):
    """Reserva realizada por un cliente sobre un servicio."""

    ESTADO_CREADA = "Creada"
    ESTADO_CONFIRMADA = "Confirmada"
    ESTADO_CANCELADA = "Cancelada"
    ESTADO_PAGADA = "Pagada"

    def __init__(self, identificador, cliente, servicio, duracion):
        super().__init__(identificador)

        if not isinstance(cliente, Cliente):
            raise ReservaInvalida("El objeto cliente no corresponde a la clase Cliente.")

        if not isinstance(servicio, Servicio):
            raise ReservaInvalida("El objeto servicio no corresponde a una clase de servicio valida.")

        if duracion <= 0:
            raise ReservaInvalida("La duracion de la reserva debe ser positiva.")

        self.cliente = cliente
        self.servicio = servicio
        self.duracion = duracion
        self.estado = self.ESTADO_CREADA
        self.fecha_registro = datetime.now()
        self.valor_pagado = 0

        logging.info(
            f"RESERVA_CREADA | Reserva={self.identificador} | Cliente={cliente.identificador} | Servicio={servicio.identificador}"
        )

    def confirmar(self):
        # try/except/finally y encadenamiento de excepciones.
        try:
            if not self.servicio.activo:
                raise ServicioNoDisponible("El servicio se encuentra inactivo o no disponible.")

            self.servicio.validar_duracion(self.duracion)
            self.estado = self.ESTADO_CONFIRMADA

        except DatoServicioInvalido as error:
            logging.error(f"CONFIRMACION_RECHAZADA | Reserva={self.identificador} | Motivo={error}")
            raise ReservaInvalida("La reserva no se pudo confirmar por reglas del servicio.") from error

        except ServicioNoDisponible as error:
            logging.error(f"CONFIRMACION_RECHAZADA | Reserva={self.identificador} | Motivo={error}")
            raise ReservaInvalida("La reserva no se pudo confirmar porque el servicio no esta disponible.") from error

        else:
            logging.info(f"RESERVA_CONFIRMADA | Reserva={self.identificador} | Estado={self.estado}")
            return "La reserva fue confirmada correctamente."

        finally:
            logging.info(f"CIERRE_CONFIRMACION | Reserva={self.identificador} | Estado_actual={self.estado}")

    def liquidar(self, descuento=0.0, iva=0.19):
        # try/except/else/finally para procesar pago sin detener el programa.
        try:
            if self.estado != self.ESTADO_CONFIRMADA:
                raise ReservaInvalida("La reserva debe estar confirmada antes de liquidar el pago.")

            total = self.servicio.calcular_valor(self.duracion, descuento, iva)
            self.valor_pagado = total
            self.estado = self.ESTADO_PAGADA

        except ExcepcionSoftwareFJ as error:
            logging.error(f"PAGO_NO_REALIZADO | Reserva={self.identificador} | Motivo={error}")
            return f"No se pudo procesar el pago: {error}"

        else:
            logging.info(f"PAGO_REALIZADO | Reserva={self.identificador} | Total={total:.2f}")
            return f"Pago realizado correctamente. Total: ${total:,.2f}"

        finally:
            logging.info(f"CIERRE_LIQUIDACION | Reserva={self.identificador} | Estado_actual={self.estado}")

    def cancelar(self):
        if self.estado == self.ESTADO_CANCELADA:
            raise ReservaInvalida("La reserva ya estaba cancelada anteriormente.")

        if self.estado == self.ESTADO_PAGADA:
            raise ReservaInvalida("No se puede cancelar una reserva que ya fue pagada.")

        self.estado = self.ESTADO_CANCELADA
        logging.warning(f"RESERVA_CANCELADA | Reserva={self.identificador}")
        return "La reserva fue cancelada correctamente."

    def obtener_resumen(self):
        fecha = self.fecha_registro.strftime("%Y-%m-%d %H:%M")
        return (
            f"Reserva {self.identificador} | Cliente: {self.cliente.nombre} | "
            f"Servicio: {self.servicio.nombre_servicio} | Duracion: {self.duracion} | "
            f"Estado: {self.estado} | Fecha: {fecha}"
        )


# ============================================================
# 8. CLASE GESTORA DEL SISTEMA
# ============================================================
# Esta clase centraliza listas internas y operaciones del programa.
# No se usa base de datos, solo objetos en memoria.

class SistemaReservasSoftwareFJ:
    """Controla clientes, servicios y reservas creadas en memoria."""

    def __init__(self):
        self.clientes = []
        self.servicios = []
        self.reservas = []

    def registrar_cliente(self, cliente):
        self.clientes.append(cliente)
        logging.info(f"CLIENTE_REGISTRADO | Cliente={cliente.identificador} | Nombre={cliente.nombre}")
        return cliente

    def registrar_servicio(self, servicio):
        self.servicios.append(servicio)
        logging.info(f"SERVICIO_REGISTRADO | Servicio={servicio.identificador} | Nombre={servicio.nombre_servicio}")
        return servicio

    def registrar_reserva(self, reserva):
        self.reservas.append(reserva)
        logging.info(f"RESERVA_ALMACENADA | Reserva={reserva.identificador}")
        return reserva

    def obtener_cliente(self, posicion):
        try:
            return self.clientes[posicion]
        except IndexError as error:
            logging.error(f"BUSQUEDA_CLIENTE_FALLIDA | Posicion={posicion}")
            raise ReservaInvalida("No existe un cliente registrado en la posicion solicitada.") from error

    def obtener_servicio(self, posicion):
        try:
            return self.servicios[posicion]
        except IndexError as error:
            logging.error(f"BUSQUEDA_SERVICIO_FALLIDA | Posicion={posicion}")
            raise ReservaInvalida("No existe un servicio registrado en la posicion solicitada.") from error


# ============================================================
# 9. FUNCION PARA EJECUTAR PRUEBAS CONTROLADAS
# ============================================================
# Permite que un error no detenga las demas operaciones.

sistema = SistemaReservasSoftwareFJ()


def ejecutar_prueba(numero, descripcion, accion):
    print("\n" + "-" * 72)
    print(f"PRUEBA {numero}: {descripcion}")
    print("-" * 72)

    try:
        resultado = accion()

    except ExcepcionSoftwareFJ as error:
        print(f"Resultado: error controlado -> {error}")
        logging.error(f"PRUEBA_FALLIDA_CONTROLADA | Numero={numero} | Descripcion={descripcion} | Error={error}")

    except Exception as error:
        print(f"Resultado: error inesperado controlado -> {error}")
        logging.exception(f"PRUEBA_FALLIDA_INESPERADA | Numero={numero} | Descripcion={descripcion}")

    else:
        print(resultado)
        logging.info(f"PRUEBA_EXITOSA | Numero={numero} | Descripcion={descripcion}")

    finally:
        print("Estado: prueba terminada. El sistema continua activo.")


# ============================================================
# 10. OPERACIONES DE SIMULACION
# ============================================================
# Se incluyen operaciones validas e invalidas, como pide la guia.


def prueba_01_cliente_correcto():
    cliente = Cliente("CLI-100", "Mariana Torres", "1002458796", "3157824455", "mariana.torres@mail.com")
    sistema.registrar_cliente(cliente)
    return cliente.obtener_resumen()


def prueba_02_cliente_correcto_dos():
    cliente = Cliente("CLI-101", "Jorge Ramirez", "79854123", "3004567890", "jorge.ramirez@mail.com")
    sistema.registrar_cliente(cliente)
    return cliente.obtener_resumen()


def prueba_03_cliente_documento_incorrecto():
    cliente = Cliente("CLI-102", "Paula Gomez", "ABCD123", "3012223344", "paula@mail.com")
    sistema.registrar_cliente(cliente)
    return cliente.obtener_resumen()


def prueba_04_cliente_telefono_incorrecto():
    cliente = Cliente("CLI-103", "Luis Fernando", "1122334455", "ABC777", "luis@mail.com")
    sistema.registrar_cliente(cliente)
    return cliente.obtener_resumen()


def prueba_05_servicio_sala_correcto():
    servicio = ServicioSalaCapacitacion("SER-200", "Sala Empresarial Norte", 62000, 25)
    sistema.registrar_servicio(servicio)
    return servicio.obtener_resumen() + "\n" + servicio.detalle_servicio()


def prueba_06_servicio_equipo_correcto():
    servicio = ServicioEquipoAudiovisual("SER-201", "Alquiler Video Beam", 48000, "EPSON-X41")
    sistema.registrar_servicio(servicio)
    return servicio.obtener_resumen() + "\n" + servicio.detalle_servicio()


def prueba_07_servicio_consultoria_correcto():
    servicio = ServicioConsultoriaTecnica("SER-202", "Consultoria En Redes", 95000, "Redes LAN")
    sistema.registrar_servicio(servicio)
    return servicio.obtener_resumen() + "\n" + servicio.detalle_servicio()


def prueba_08_servicio_tarifa_errada():
    servicio = ServicioConsultoriaTecnica("SER-203", "Consultoria En Seguridad", 0, "Ciberseguridad")
    sistema.registrar_servicio(servicio)
    return servicio.obtener_resumen()


def prueba_09_reserva_confirmada_y_pagada():
    cliente = sistema.obtener_cliente(0)
    servicio = sistema.obtener_servicio(0)
    reserva = Reserva("RES-300", cliente, servicio, 4)
    sistema.registrar_reserva(reserva)
    mensaje_confirmacion = reserva.confirmar()
    mensaje_pago = reserva.liquidar(descuento=0.08, iva=0.19)
    return reserva.obtener_resumen() + "\n" + mensaje_confirmacion + "\n" + mensaje_pago


def prueba_10_reserva_duracion_excesiva():
    cliente = sistema.obtener_cliente(1)
    servicio = sistema.obtener_servicio(2)
    reserva = Reserva("RES-301", cliente, servicio, 9)
    sistema.registrar_reserva(reserva)
    return reserva.confirmar()


def prueba_11_reserva_servicio_inactivo():
    cliente = sistema.obtener_cliente(0)
    servicio = sistema.obtener_servicio(1)
    servicio.desactivar()
    reserva = Reserva("RES-302", cliente, servicio, 2)
    sistema.registrar_reserva(reserva)
    return reserva.confirmar()


def prueba_12_pago_sin_confirmacion():
    cliente = sistema.obtener_cliente(1)
    servicio = sistema.obtener_servicio(0)
    reserva = Reserva("RES-303", cliente, servicio, 3)
    sistema.registrar_reserva(reserva)
    return reserva.liquidar(descuento=0.05, iva=0.19)


def prueba_13_cancelacion_correcta():
    cliente = sistema.obtener_cliente(1)
    servicio = sistema.obtener_servicio(2)
    reserva = Reserva("RES-304", cliente, servicio, 2)
    sistema.registrar_reserva(reserva)
    reserva.confirmar()
    mensaje = reserva.cancelar()
    return reserva.obtener_resumen() + "\n" + mensaje


def prueba_14_busqueda_inexistente():
    cliente = sistema.obtener_cliente(20)
    return cliente.obtener_resumen()


# ============================================================
# 11. EJECUCION DEL PROGRAMA
# ============================================================

if __name__ == "__main__":
    print("SISTEMA DE GESTION DE CLIENTES, SERVICIOS Y RESERVAS")
    print("Empresa simulada: Software FJ")
    print("Inicio de pruebas del componente practico Fase 4")

    logging.info("INICIO_EJECUCION | Sistema Software FJ | Fase 4")

    ejecutar_prueba(1, "Registrar cliente valido Mariana Torres", prueba_01_cliente_correcto)
    ejecutar_prueba(2, "Registrar cliente valido Jorge Ramirez", prueba_02_cliente_correcto_dos)
    ejecutar_prueba(3, "Intentar registrar cliente con documento invalido", prueba_03_cliente_documento_incorrecto)
    ejecutar_prueba(4, "Intentar registrar cliente con telefono invalido", prueba_04_cliente_telefono_incorrecto)
    ejecutar_prueba(5, "Registrar servicio valido de sala", prueba_05_servicio_sala_correcto)
    ejecutar_prueba(6, "Registrar servicio valido de equipo audiovisual", prueba_06_servicio_equipo_correcto)
    ejecutar_prueba(7, "Registrar servicio valido de consultoria", prueba_07_servicio_consultoria_correcto)
    ejecutar_prueba(8, "Intentar registrar servicio con tarifa cero", prueba_08_servicio_tarifa_errada)
    ejecutar_prueba(9, "Crear reserva confirmada y pagada", prueba_09_reserva_confirmada_y_pagada)
    ejecutar_prueba(10, "Intentar reserva con duracion excesiva", prueba_10_reserva_duracion_excesiva)
    ejecutar_prueba(11, "Intentar reserva con servicio inactivo", prueba_11_reserva_servicio_inactivo)
    ejecutar_prueba(12, "Intentar pago sin confirmar reserva", prueba_12_pago_sin_confirmacion)
    ejecutar_prueba(13, "Cancelar una reserva confirmada", prueba_13_cancelacion_correcta)
    ejecutar_prueba(14, "Buscar cliente inexistente para probar encadenamiento", prueba_14_busqueda_inexistente)

    logging.info("FIN_EJECUCION | Sistema Software FJ | Fase 4")

    print("\n" + "=" * 72)
    print("FIN DE LA SIMULACION")
    print("El archivo eventos.log contiene el registro de eventos y errores.")
    print("=" * 72)
