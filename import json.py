import json
import os
from datetime import datetime
from typing import Dict, List, Tuple
import getpass


class CajeroAutomatico:
    """Sistema de Cajero Automático Inteligente"""
    
    def __init__(self, archivo_datos: str = "datos_cajero.json"):
        self.archivo_datos = archivo_datos
        self.usuario_actual = None
        self.usuarios = self._cargar_datos()
        
    def _cargar_datos(self) -> Dict:
        """Carga los datos de usuarios desde archivo JSON"""
        if os.path.exists(self.archivo_datos):
            try:
                with open(self.archivo_datos, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                return self._crear_usuarios_iniciales()
        else:
            return self._crear_usuarios_iniciales()
    
    def _crear_usuarios_iniciales(self) -> Dict:
        """Crea usuarios de prueba iniciales"""
        usuarios = {
            "user1": {
                "pin": "1234",
                "saldo": 5000.00,
                "nombre": "Juan Pérez",
                "transacciones": []
            },
            "user2": {
                "pin": "5678",
                "saldo": 10000.00,
                "nombre": "María García",
                "transacciones": []
            },
            "user3": {
                "pin": "9012",
                "saldo": 3500.50,
                "nombre": "Carlos López",
                "transacciones": []
            }
        }
        self._guardar_datos(usuarios)
        return usuarios
    
    def _guardar_datos(self, datos: Dict = None) -> None:
        """Guarda los datos de usuarios en archivo JSON"""
        if datos is None:
            datos = self.usuarios
        
        with open(self.archivo_datos, 'w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    
    def _registrar_transaccion(self, tipo: str, monto: float, descripcion: str = "") -> None:
        """Registra una transacción en el historial del usuario"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        transaccion = {
            "fecha": timestamp,
            "tipo": tipo,
            "monto": monto,
            "saldo_resultante": self.usuarios[self.usuario_actual]["saldo"],
            "descripcion": descripcion
        }
        self.usuarios[self.usuario_actual]["transacciones"].append(transaccion)
        self._guardar_datos()
    
    def iniciar_sesion(self) -> bool:
        """Inicia sesión con usuario y PIN"""
        print("\n" + "="*50)
        print("🔐 INICIAR SESIÓN")
        print("="*50)
        
        intentos = 3
        while intentos > 0:
            usuario = input("\n📝 Ingrese su usuario: ").strip()
            
            if usuario not in self.usuarios:
                print(f"❌ Usuario no encontrado. Intentos restantes: {intentos - 1}")
                intentos -= 1
                continue
            
            pin = getpass.getpass("🔑 Ingrese su PIN: ")
            
            if self.usuarios[usuario]["pin"] != pin:
                print(f"❌ PIN incorrecto. Intentos restantes: {intentos - 1}")
                intentos -= 1
                continue
            
            self.usuario_actual = usuario
            nombre = self.usuarios[usuario]["nombre"]
            print(f"\n✅ ¡Bienvenido, {nombre}!")
            return True
        
        print("\n❌ Ha excedido el número de intentos. Acceso denegado.")
        return False
    
    def consultar_saldo(self) -> None:
        """Muestra el saldo actual del usuario"""
        if not self.usuario_actual:
            print("❌ Debe iniciar sesión primero.")
            return
        
        saldo = self.usuarios[self.usuario_actual]["saldo"]
        nombre = self.usuarios[self.usuario_actual]["nombre"]
        
        print("\n" + "="*50)
        print("💰 CONSULTAR SALDO")
        print("="*50)
        print(f"Titular: {nombre}")
        print(f"Saldo actual: ${saldo:,.2f}")
        print("="*50)
    
    def depositar(self) -> None:
        """Realiza un depósito a la cuenta"""
        if not self.usuario_actual:
            print("❌ Debe iniciar sesión primero.")
            return
        
        print("\n" + "="*50)
        print("📥 DEPOSITAR DINERO")
        print("="*50)
        
        try:
            monto = float(input("💵 Ingrese el monto a depositar: $"))
            
            if monto <= 0:
                print("❌ El monto debe ser positivo.")
                return
            
            self.usuarios[self.usuario_actual]["saldo"] += monto
            self._registrar_transaccion("DEPÓSITO", monto, f"Depósito de efectivo")
            
            nuevo_saldo = self.usuarios[self.usuario_actual]["saldo"]
            print(f"\n✅ Depósito exitoso de ${monto:,.2f}")
            print(f"Nuevo saldo: ${nuevo_saldo:,.2f}")
            
        except ValueError:
            print("❌ Ingrese un monto válido (números).")
    
    def retirar(self) -> None:
        """Realiza un retiro de la cuenta"""
        if not self.usuario_actual:
            print("❌ Debe iniciar sesión primero.")
            return
        
        print("\n" + "="*50)
        print("📤 RETIRAR DINERO")
        print("="*50)
        
        try:
            monto = float(input("💵 Ingrese el monto a retirar: $"))
            saldo_actual = self.usuarios[self.usuario_actual]["saldo"]
            
            if monto <= 0:
                print("❌ El monto debe ser positivo.")
                return
            
            if monto > saldo_actual:
                print(f"❌ Saldo insuficiente.")
                print(f"   Saldo disponible: ${saldo_actual:,.2f}")
                print(f"   Monto solicitado: ${monto:,.2f}")
                return
            
            self.usuarios[self.usuario_actual]["saldo"] -= monto
            self._registrar_transaccion("RETIRO", monto, f"Retiro de efectivo")
            
            nuevo_saldo = self.usuarios[self.usuario_actual]["saldo"]
            print(f"\n✅ Retiro exitoso de ${monto:,.2f}")
            print(f"Nuevo saldo: ${nuevo_saldo:,.2f}")
            print("💳 Por favor, retire su dinero.")
            
        except ValueError:
            print("❌ Ingrese un monto válido (números).")
    
    def ver_historial(self) -> None:
        """Muestra el historial de transacciones"""
        if not self.usuario_actual:
            print("❌ Debe iniciar sesión primero.")
            return
        
        transacciones = self.usuarios[self.usuario_actual]["transacciones"]
        
        print("\n" + "="*70)
        print("📋 HISTORIAL DE TRANSACCIONES")
        print("="*70)
        
        if not transacciones:
            print("No hay transacciones registradas.")
        else:
            print(f"{'Fecha':<20} {'Tipo':<12} {'Monto':<15} {'Saldo':<15}")
            print("-"*70)
            
            for trans in transacciones:
                print(f"{trans['fecha']:<20} {trans['tipo']:<12} "
                      f"${trans['monto']:>13,.2f} ${trans['saldo_resultante']:>13,.2f}")
            
            print("-"*70)
            print(f"Total de transacciones: {len(transacciones)}")
        
        print("="*70)
    
    def cambiar_pin(self) -> None:
        """Permite cambiar el PIN de la cuenta"""
        if not self.usuario_actual:
            print("❌ Debe iniciar sesión primero.")
            return
        
        print("\n" + "="*50)
        print("🔑 CAMBIAR PIN")
        print("="*50)
        
        pin_actual = getpass.getpass("Ingrese su PIN actual: ")
        
        if self.usuarios[self.usuario_actual]["pin"] != pin_actual:
            print("❌ PIN incorrecto.")
            return
        
        nuevo_pin = getpass.getpass("Ingrese el nuevo PIN (4 dígitos): ")
        confirmar_pin = getpass.getpass("Confirme el nuevo PIN: ")
        
        if len(nuevo_pin) != 4 or not nuevo_pin.isdigit():
            print("❌ El PIN debe tener exactamente 4 dígitos.")
            return
        
        if nuevo_pin != confirmar_pin:
            print("❌ Los PINs no coinciden.")
            return
        
        self.usuarios[self.usuario_actual]["pin"] = nuevo_pin
        self._guardar_datos()
        print("✅ PIN cambiado exitosamente.")
    
    def mostrar_menu(self) -> None:
        """Muestra el menú principal"""
        print("\n" + "="*50)
        print("🏦 CAJERO AUTOMÁTICO INTELIGENTE")
        print("="*50)
        print("1️⃣  Consultar saldo")
        print("2️⃣  Depositar dinero")
        print("3️⃣  Retirar dinero")
        print("4️⃣  Ver historial de transacciones")
        print("5️⃣  Cambiar PIN")
        print("6️⃣  Cerrar sesión")
        print("0️⃣  Salir del sistema")
        print("="*50)
    
    def ejecutar(self) -> None:
        """Ejecuta el sistema principal del cajero"""
        print("\n" + "🎉"*25)
        print("BIENVENIDO AL CAJERO AUTOMÁTICO INTELIGENTE".center(50))
        print("🎉"*25)
        
        while True:
            if not self.usuario_actual:
                if not self.iniciar_sesion():
                    continuar = input("\n¿Desea intentar de nuevo? (s/n): ").lower()
                    if continuar != 's':
                        print("\n👋 ¡Hasta luego!")
                        break
                    continue
            
            self.mostrar_menu()
            opcion = input("\nSeleccione una opción: ").strip()
            
            if opcion == "1":
                self.consultar_saldo()
            elif opcion == "2":
                self.depositar()
            elif opcion == "3":
                self.retirar()
            elif opcion == "4":
                self.ver_historial()
            elif opcion == "5":
                self.cambiar_pin()
            elif opcion == "6":
                self.usuario_actual = None
                print("\n✅ Sesión cerrada. Gracias por usar nuestro cajero.")
            elif opcion == "0":
                print("\n👋 ¡Hasta luego! Gracias por usar nuestro cajero automático.")
                break
            else:
                print("❌ Opción inválida. Intente de nuevo.")


def main():
    """Función principal"""
    cajero = CajeroAutomatico()
    
    print("\n📌 USUARIOS DE PRUEBA:")
    print("   Usuario: user1 | PIN: 1234 | Saldo: $5,000.00")
    print("   Usuario: user2 | PIN: 5678 | Saldo: $10,000.00")
    print("   Usuario: user3 | PIN: 9012 | Saldo: $3,500.50")
    
    cajero.ejecutar()


if __name__ == "__main__":
    main()