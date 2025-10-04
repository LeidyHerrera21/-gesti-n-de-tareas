# app.py
from flask import Flask, jsonify, request, send_from_directory
from datetime import datetime
import json
import os

app = Flask(__name__, static_folder="static", static_url_path="/static")

# ----- Clase Tarea y Gestor adaptadas -----
class Tarea:
    def __init__(self, id, titulo, descripcion, fecha, prioridad, estado="Pendiente"):
        self.id = id
        self.titulo = titulo
        self.descripcion = descripcion
        self.fecha = fecha
        self.prioridad = prioridad
        self.estado = estado

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "fecha": self.fecha,
            "prioridad": self.prioridad,
            "estado": self.estado
        }

class GestorTareas:
    FNAME = "tareas.json"

    def __init__(self):
        self.tareas = []
        self.cargar()

    def guardar(self):
        with open(self.FNAME, "w", encoding="utf-8") as f:
            json.dump([t.to_dict() for t in self.tareas], f, indent=4, ensure_ascii=False)

    def cargar(self):
        try:
            with open(self.FNAME, "r", encoding="utf-8") as f:
                datos = json.load(f)
                self.tareas = [Tarea(**t) for t in datos]
        except (FileNotFoundError, json.JSONDecodeError):
            self.tareas = []

    def listar(self):
        return [t.to_dict() for t in self.tareas]

    def crear(self, titulo, descripcion, fecha, prioridad):
        nueva_id = 1 if not self.tareas else max(t.id for t in self.tareas) + 1
        tarea = Tarea(nueva_id, titulo, descripcion, fecha, prioridad)
        self.tareas.append(tarea)
        self.guardar()
        return tarea.to_dict()

    def actualizar(self, id, datos):
        for t in self.tareas:
            if t.id == id:
                t.titulo = datos.get("titulo", t.titulo)
                t.descripcion = datos.get("descripcion", t.descripcion)
                t.fecha = datos.get("fecha", t.fecha)
                t.prioridad = datos.get("prioridad", t.prioridad)
                t.estado = datos.get("estado", t.estado)
                self.guardar()
                return t.to_dict()
        return None

    def eliminar(self, id):
        inicial = len(self.tareas)
        self.tareas = [t for t in self.tareas if t.id != id]
        if len(self.tareas) < inicial:
            self.guardar()
            return True
        return False

gestor = GestorTareas()

# ----- Rutas API -----
@app.route("/api/tareas", methods=["GET"])
def api_listar():
    return jsonify(gestor.listar())

@app.route("/api/tareas", methods=["POST"])
def api_crear():
    data = request.get_json()
    # validaciones simples
    titulo = data.get("titulo", "").strip()
    fecha = data.get("fecha", "").strip()
    prioridad = data.get("prioridad", "Media")
    if not titulo or not fecha:
        return jsonify({"error": "titulo y fecha requeridos"}), 400
    tarea = gestor.crear(titulo, data.get("descripcion", ""), fecha, prioridad)
    return jsonify(tarea), 201

@app.route("/api/tareas/<int:id>", methods=["PUT"])
def api_actualizar(id):
    data = request.get_json()
    tarea = gestor.actualizar(id, data)
    if tarea:
        return jsonify(tarea)
    return jsonify({"error": "No existe tarea con id especificado"}), 404

@app.route("/api/tareas/<int:id>", methods=["DELETE"])
def api_eliminar(id):
    ok = gestor.eliminar(id)
    if ok:
        return jsonify({"mensaje": "Eliminado"})
    return jsonify({"error": "No existe tarea con id especificado"}), 404

# Descargar/servir archivo JSON (opcional)
@app.route("/download")
def download_json():
    if os.path.exists(gestor.FNAME):
        return send_from_directory(".", gestor.FNAME, as_attachment=True)
    return jsonify({"error": "No hay archivo para descargar."}), 404

# Servir la interfaz
@app.route("/")
def index():
    return send_from_directory("index.html")

if __name__ == "__main__":
    app.run(debug=True)
