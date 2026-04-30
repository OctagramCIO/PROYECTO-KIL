import socket
import datetime

def escanear_puertos(host, puertos):
    resultados = []
    for puerto in puertos:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        try:
            sock.connect((host, puerto))
            resultados.append((puerto, "ABIERTO"))
        except:
            resultados.append((puerto, "CERRADO"))
        finally:
            sock.close()
    return resultados

def guardar_log(host, resultados):
    fecha = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("log_seguridad.txt", "a") as f:
        f.write(f"\n[{fecha}] Escaneo de {host}\n")
        for puerto, estado in resultados:
            f.write(f"Puerto {puerto}: {estado}\n")

if __name__ == "__main__":
    host = "127.0.0.1"  # localhost
    puertos = [21, 22, 80, 443, 3306]  # lista inicial de puertos comunes
    resultados = escanear_puertos(host, puertos)
    guardar_log(host, resultados)
    print("Escaneo completado. Revisa log_seguridad.txt")
