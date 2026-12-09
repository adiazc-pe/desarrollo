#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Métricas Kanban E4 - Trello, programa autónomo y de solo lectura.
Python 3.9+; no requiere instalar librerías adicionales.
"""

import csv
import json
import os
import statistics
from collections import defaultdict
from datetime import datetime, date, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

# =============================================================
# 1. CONFIGURACIÓN: variables de entorno de GitHub Actions
#    ID del tablero no es secreto; API Key y Token sí lo son.
# =============================================================
ID_BOARD = os.environ.get("TRELLO_BOARD_ID", "GzgWdXD1").strip()
API_KEY = os.environ.get("TRELLO_API_KEY", "a067c07b352cae81143d6baf061e758e").strip()
TOKEN = os.environ.get("TRELLO_TOKEN", "ATTAbe1853a34b4088294dfbf27994f333c808553a4fdc5cba68e5c329e18842b6ddF142DBDB").strip()

# Fechas del periodo a medir (incluidas). Pueden recibirse del workflow.
FECHA_DESDE = os.environ.get("SPRINT_DESDE", "2026-12-01").strip()
FECHA_HASTA = os.environ.get("SPRINT_HASTA", "2026-12-14").strip()

WIP_MAXIMO = 2
COLUMNAS_WIP = {"En curso", "En verificación"}
COLUMNA_TERMINADO = "Terminado"
CARPETA_SALIDA = "Reportes_Metricas_E4"

# Lima usa UTC-05:00 durante todo el año.
LIMA = timezone(timedelta(hours=-5))
UTC = timezone.utc
API_BASE = "https://api.trello.com/1"


def consultar(endpoint, parametros=None):
    """GET autenticado a Trello. No modifica ningún dato."""
    params = {"key": API_KEY, "token": TOKEN}
    params.update(parametros or {})
    url = f"{API_BASE}{endpoint}?{urlencode(params)}"
    try:
        request = Request(url, headers={"Accept": "application/json"})
        with urlopen(request, timeout=30) as respuesta:
            return json.load(respuesta)
    except HTTPError as exc:
        # Evita imprimir la URL: contiene las credenciales.
        raise RuntimeError(
            f"Trello respondió HTTP {exc.code}. Comprueba el ID, "
            "los permisos y las credenciales."
        ) from None
    except URLError:
        raise RuntimeError("No se pudo conectar con Trello. Revisa Internet.") from None


def fecha_evento(valor):
    return datetime.fromisoformat(valor.replace("Z", "+00:00")).astimezone(UTC)


def fecha_local(valor):
    return valor.astimezone(LIMA).strftime("%Y-%m-%d %H:%M:%S") if valor else ""


def duracion_dias(inicio, fin):
    return round((fin - inicio).total_seconds() / 86400, 3)


def obtener_acciones(id_tablero):
    """Lee todas las páginas del historial de movimientos y creaciones."""
    acciones = []
    antes = None
    ids_vistos = set()
    while True:
        parametros = {
            "filter": "updateCard:idList,createCard",
            "limit": 1000,
            "fields": "id,type,date,data",
        }
        if antes:
            parametros["before"] = antes
        pagina = consultar(f"/boards/{id_tablero}/actions", parametros)
        if not isinstance(pagina, list):
            raise RuntimeError("Formato inesperado del historial de Trello.")
        nuevas = [a for a in pagina if a.get("id") not in ids_vistos]
        if pagina and not nuevas:
            raise RuntimeError("La paginación del historial no avanzó.")
        for accion in nuevas:
            ids_vistos.add(accion["id"])
        acciones.extend(nuevas)
        if len(pagina) < 1000:
            break
        antes = pagina[-1]["id"]
    return acciones


def construir_historial(acciones, nombres_listas):
    """Organiza los movimientos por tarjeta en orden cronológico."""
    historial = defaultdict(list)
    for accion in acciones:
        datos = accion.get("data") or {}
        tarjeta = (datos.get("card") or {}).get("id")
        if not tarjeta or not accion.get("date"):
            continue
        anterior = datos.get("listBefore") or {}
        posterior = (datos.get("list") if accion.get("type") == "createCard"
                     else datos.get("listAfter")) or {}
        if not posterior:
            continue
        origen = nombres_listas.get(anterior.get("id"), anterior.get("name"))
        destino = nombres_listas.get(posterior.get("id"), posterior.get("name"))
        if destino:
            historial[tarjeta].append((fecha_evento(accion["date"]), origen, destino))
    for movimientos in historial.values():
        movimientos.sort(key=lambda movimiento: movimiento[0])
    return historial


def analizar_tarjeta(tarjeta, estado, movimientos, desde, hasta, corte):
    """Un ciclo inicia al entrar a WIP y se cierra al llegar a Terminado."""
    comienzo = None
    cierres = []
    for momento, origen, destino in movimientos:
        if destino in COLUMNAS_WIP and origen not in COLUMNAS_WIP:
            # Primer ingreso a trabajo activo desde el cierre anterior.
            if comienzo is None:
                comienzo = momento
        elif destino == COLUMNA_TERMINADO and origen != COLUMNA_TERMINADO:
            dias = duracion_dias(comienzo, momento) if comienzo else None
            cierres.append((momento, dias))
            comienzo = None
        elif origen == COLUMNA_TERMINADO and destino != COLUMNA_TERMINADO:
            # Una tarjeta reabierta debe tener un nuevo inicio verificable.
            comienzo = None

    activa = not tarjeta.get("closed", False) and estado in COLUMNAS_WIP
    edad = duracion_dias(comienzo, corte) if activa and comienzo else None
    cierres_periodo = [(momento, dias) for momento, dias in cierres
                       if desde <= momento < hasta]
    ciclos_validos = [dias for _, dias in cierres_periodo if dias is not None]
    return {
        "ID_tarjeta": tarjeta["id"],
        "Tarjeta": tarjeta.get("name", ""),
        "Estado_actual": estado,
        "Archivada": "Sí" if tarjeta.get("closed") else "No",
        "Cuenta_WIP": "Sí" if activa else "No",
        "Fecha_inicio_activo": fecha_local(comienzo) if activa else "",
        "Work_Item_Age_dias": edad if edad is not None else (
            "No calculable" if activa else "No aplica"),
        "Finalizaciones_periodo": len(cierres_periodo),
        "Throughput_cuenta": 1 if cierres_periodo else 0,
        "Cycle_Time_periodo_dias": ciclos_validos[-1] if ciclos_validos else (
            "No calculable" if cierres_periodo else "No aplica"),
        "Ultima_finalizacion": fecha_local(cierres[-1][0]) if cierres else "",
        "URL": tarjeta.get("shortUrl", ""),
    }


def guardar_csv(ruta, registros, columnas):
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas, delimiter=";")
        escritor.writeheader()
        escritor.writerows(registros)


def ejecutar():
    if not all((ID_BOARD, API_KEY, TOKEN)):
        raise RuntimeError("Completa el ID_BOARD, API_KEY y TOKEN.")
    if (API_KEY, TOKEN) == ("AlexMaya", "abcdefghijk"):
        raise RuntimeError("Reemplaza la API Key y el Token ficticios antes de ejecutar.")

    inicio_dia = date.fromisoformat(FECHA_DESDE)
    fin_dia = date.fromisoformat(FECHA_HASTA)
    if fin_dia < inicio_dia:
        raise RuntimeError("FECHA_HASTA no puede ser anterior a FECHA_DESDE.")
    desde = datetime.combine(inicio_dia, datetime.min.time(), LIMA).astimezone(UTC)
    hasta = datetime.combine(fin_dia + timedelta(days=1), datetime.min.time(), LIMA).astimezone(UTC)
    corte = datetime.now(UTC)

    print("Consultando Trello (solo lectura)...")
    tablero = consultar(f"/boards/{ID_BOARD}", {"fields": "id,name,url"})
    listas = consultar(f"/boards/{ID_BOARD}/lists", {
        "filter": "all", "fields": "id,name,closed"})
    tarjetas = consultar(f"/boards/{ID_BOARD}/cards", {
        "filter": "all", "fields": "id,name,idList,closed,shortUrl"})
    acciones = obtener_acciones(ID_BOARD)
    nombres_listas = {lista["id"]: lista["name"] for lista in listas}
    historial = construir_historial(acciones, nombres_listas)

    detalle = []
    observaciones = []
    for tarjeta in tarjetas:
        estado = nombres_listas.get(tarjeta.get("idList"), "Lista no encontrada")
        fila = analizar_tarjeta(tarjeta, estado,
                               historial.get(tarjeta["id"], []),
                               desde, hasta, corte)
        detalle.append(fila)
        if fila["Cuenta_WIP"] == "Sí" and fila["Work_Item_Age_dias"] == "No calculable":
            observaciones.append(f'{fila["Tarjeta"]}: falta fecha de inicio verificable.')
        if fila["Finalizaciones_periodo"] and fila["Cycle_Time_periodo_dias"] == "No calculable":
            observaciones.append(f'{fila["Tarjeta"]}: falta inicio del ciclo terminado.')

    wip = sum(fila["Cuenta_WIP"] == "Sí" for fila in detalle)
    throughput = sum(fila["Throughput_cuenta"] for fila in detalle)
    tiempos = [fila["Cycle_Time_periodo_dias"] for fila in detalle
               if isinstance(fila["Cycle_Time_periodo_dias"], (float, int))]
    edades = [fila["Work_Item_Age_dias"] for fila in detalle
              if isinstance(fila["Work_Item_Age_dias"], (float, int))]
    resumen = {
        "tablero": tablero.get("name"),
        "url": tablero.get("url"),
        "fecha_corte_Lima": fecha_local(corte),
        "periodo_desde": FECHA_DESDE,
        "periodo_hasta": FECHA_HASTA,
        "WIP_actual": wip,
        "WIP_limite": WIP_MAXIMO,
        "WIP_excedido": wip > WIP_MAXIMO,
        "Throughput_tarjetas": throughput,
        "Cycle_Time_promedio_dias": round(statistics.mean(tiempos), 3) if tiempos else "No calculable",
        "Cycle_Time_muestras": len(tiempos),
        "Work_Item_Age_promedio_dias": round(statistics.mean(edades), 3) if edades else "No calculable",
        "Work_Item_Age_muestras": len(edades),
        "acciones_historicas_consultadas": len(acciones),
        "observaciones": observaciones,
    }
    if not acciones:
        resumen["observaciones"].append(
            "No se recuperaron eventos de inicio/finalización; revisar si aún no hubo movimientos.")

    salida = Path(__file__).resolve().parent / CARPETA_SALIDA
    salida.mkdir(exist_ok=True)
    guardar_csv(salida / "01_Resumen_Metricas_E4.csv",
                [{"Indicador": k, "Resultado": json.dumps(v, ensure_ascii=False)
                  if isinstance(v, list) else v} for k, v in resumen.items()],
                ["Indicador", "Resultado"])
    columnas = list(detalle[0]) if detalle else ["ID_tarjeta", "Tarjeta"]
    guardar_csv(salida / "02_Detalle_Tarjetas_E4.csv", detalle, columnas)
    (salida / "03_Reporte_Metricas_E4.json").write_text(
        json.dumps({"resumen": resumen, "detalle": detalle},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nMÉTRICAS KANBAN – E4 TRIBU 2")
    print("Tablero:", resumen["tablero"])
    print("Periodo:", FECHA_DESDE, "a", FECHA_HASTA)
    print(f"WIP: {wip} / {WIP_MAXIMO}")
    print("Throughput:", throughput, "tarjetas")
    print("Cycle Time promedio:", resumen["Cycle_Time_promedio_dias"], "días")
    print("Work Item Age promedio:", resumen["Work_Item_Age_promedio_dias"], "días")
    print("Eventos consultados:", len(acciones))
    if resumen["observaciones"]:
        print("\nOBSERVACIONES:")
        for nota in resumen["observaciones"]:
            print(" -", nota)
    print("\nArchivos creados en:", salida)
    print(" - 01_Resumen_Metricas_E4.csv")
    print(" - 02_Detalle_Tarjetas_E4.csv")
    print(" - 03_Reporte_Metricas_E4.json")


if __name__ == "__main__":
    try:
        ejecutar()
    except (RuntimeError, ValueError) as error:
        print("ERROR:", error)
        raise SystemExit(1)
