import random
from nutriapp.models import Usuario, AlimentoExterno

def generar_recomendacion(usuario_id):
    """
    Genera recomendaciones automáticas basadas en datos del usuario y alimentos externos.
    """
    usuario = Usuario.objects.get(id_usuario=usuario_id)
    alimentos = list(AlimentoExterno.objects.all())

    if not alimentos:
        return {"error": "No hay alimentos registrados. Ejecuta el scraper primero."}

    # --- Calcular calorías requeridas ---
    if usuario.genero.lower() == "masculino":
        calorias_requeridas = 66 + (13.7 * usuario.peso) + (5 * usuario.altura) - (6.8 * usuario.edad)
    else:
        calorias_requeridas = 655 + (9.6 * usuario.peso) + (1.8 * usuario.altura) - (4.7 * usuario.edad)

    niveles = {
        "sedentario": 1.2,
        "ligero": 1.375,
        "moderado": 1.55,
        "activo": 1.725,
        "muy activo": 1.9
    }
    factor = niveles.get(usuario.nivel_actividad.lower(), 1.2)
    calorias_requeridas *= factor

    # --- Agrupar alimentos por nombre ---
    agrupados = {}
    for a in alimentos:
        if a.nombre not in agrupados:
            agrupados[a.nombre] = []
        agrupados[a.nombre].append({
            "propiedad": a.propiedades,
            "valor": float(a.valores or 0)
        })

    # --- Seleccionar comidas automáticamente ---
    seleccion = []
    total_calorias = 0

    for nombre, props in agrupados.items():
        cal = next((p["valor"] for p in props if "Calorías" in p["propiedad"]), 0)
        if cal > 0 and total_calorias + cal <= calorias_requeridas:
            seleccion.append({
                "nombre": nombre,
                "propiedades": props
            })
            total_calorias += cal

    nota = "Se recomienda una dieta balanceada según su perfil corporal."

    return {
        "usuario": usuario.nombre,
        "calorias_objetivo": round(calorias_requeridas, 2),
        "total_calorias": round(total_calorias, 2),
        "comidas": seleccion,
        "nota": nota
    }
