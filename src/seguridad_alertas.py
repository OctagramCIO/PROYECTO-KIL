import socket
import datetime
import psutil
import tkinter as tk
from tkinter import messagebox

# --- Función para mostrar alerta gráfica ---
def mostrar_alerta(mensaje):
    root = tk.Tk()
    root.withdraw()  # Oculta la ventana principal
    messagebox.showwarning("ALERTA DE SEGURIDAD", mensaje)
    root.destroy()

# --- Escaneo de puertos ---
def escanear_puertos(host, puertos):
    resultados = []
    for puerto in puertos:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect((host, puerto))
            resultados.append((puerto, "ABIERTO"))
            alerta = f"⚠️ Puerto {puerto} está ABIERTO en {host}"
            print(alerta)
            mostrar_alerta(alerta)
        except:
            resultados.append((puerto, "CERRADO"))
        finally:
            sock.close()
    return resultados

def guardar_log_puertos(host, resultados):
    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("log_seguridad.txt", "a") as f:
        f.write(f"\n[{fecha}] Escaneo de {host}\n")
        for puerto, estado in resultados:
            f.write(f"Puerto {puerto}: {estado}\n")

# --- Monitoreo de procesos ---
def monitorear_procesos():
    procesos = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            procesos.append(proc.info)
            if "hack" in proc.info['name'].lower():  # ejemplo de alerta
                alerta = f"⚠️ Proceso sospechoso detectado -> {proc.info['name']}"
                print(alerta)
                mostrar_alerta(alerta)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return procesos

def guardar_log_procesos(procesos):
    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("log_procesos.txt", "a") as f:
        f.write(f"\n[{fecha}] Procesos activos:\n")
        for p in procesos:
            f.write(f"PID {p['pid']} - {p['name']}\n")

# --- Menú principal ---
def menu():
    print("\n--- Programa de Seguridad ---")
    print("1. Escanear puertos")
    print("2. Monitorear procesos")
    print("3. Salir")

    opcion = input("Selecciona una opción: ")

    if opcion == "1":
        host = "127.0.0.1"  # localhost
        puertos = [21, 22, 80, 443, 3306]
        resultados = escanear_puertos(host, puertos)
        guardar_log_puertos(host, resultados)
        print("Escaneo completado. Revisa log_seguridad.txt")
    elif opcion == "2":
        procesos = monitorear_procesos()
        guardar_log_procesos(procesos)
        print("Monitoreo completado. Revisa log_procesos.txt")
    elif opcion == "3":
        print("Saliendo del programa...")
        exit()
    else:
        print("Opción inválida, intenta de nuevo.")

if __name__ == "__main__":
    while True:
        menu()
