import psutil
import datetime

def monitorear_procesos():
    procesos = []
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            procesos.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return procesos

def guardar_log_procesos(procesos):
    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("log_procesos.txt", "a") as f:
        f.write(f"\n[{fecha}] Procesos activos:\n")
        for p in procesos:
            f.write(f"PID {p['pid']} - {p['name']}\n")

if __name__ == "__main__":
    procesos = monitorear_procesos()
    guardar_log_procesos(procesos)
    print("Monitoreo completado. Revisa log_procesos.txt")
