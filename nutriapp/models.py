from django.db import models
from django.core.validators import MinValueValidator

from django.dispatch import receiver
from django.db.models.signals import post_save

# -----------------------------
# ENTIDAD: USUARIO
# -----------------------------
class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    edad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    peso = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    altura = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0)])
    genero = models.CharField(max_length=20)
    nivel_actividad = models.CharField(max_length=50)
    horario_alimentacion = models.CharField(max_length=100)
    preferencias = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.nombre} ({self.edad} años)"


# -----------------------------
# ENTIDAD: META
# -----------------------------
class Meta(models.Model):
    id_meta = models.AutoField(primary_key=True)
    tipo_meta = models.CharField(max_length=100)
    descripcion = models.TextField()
    fecha_inicio = models.DateField(auto_now_add=True)
    fecha_fin = models.DateField()
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='metas')

    def __str__(self):
        return f"{self.tipo_meta} - {self.usuario.nombre}"


# -----------------------------
# ENTIDAD: DIETA
# -----------------------------
class Dieta(models.Model):
    id_dieta = models.AutoField(primary_key=True)
    tipo_dieta = models.CharField(max_length=100)
    descripcion = models.TextField()
    usuarios = models.ManyToManyField(Usuario, through='UsuarioDieta', related_name='dietas')

    def __str__(self):
        return f"{self.tipo_dieta}"

    def calorias_totales(self):
        return sum([ci.comida.calorias for ci in self.comidadieta_set.all()])


class UsuarioDieta(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    dieta = models.ForeignKey(Dieta, on_delete=models.CASCADE)
    fecha_asignacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.nombre} - {self.dieta.tipo_dieta}"


# -----------------------------
# ENTIDAD: ALERGIA
# -----------------------------
class Alergia(models.Model):
    id_alergia = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    severidad = models.CharField(max_length=50)
    usuarios = models.ManyToManyField(Usuario, through='UsuarioAlergia', related_name='alergias')

    def __str__(self):
        return f"{self.nombre} ({self.severidad})"


class UsuarioAlergia(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    alergia = models.ForeignKey(Alergia, on_delete=models.CASCADE)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.nombre} - {self.alergia.nombre}"


# -----------------------------
# ENTIDAD: INGREDIENTE
# -----------------------------
class Ingrediente(models.Model):
    id_ingrediente = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    calorias_100g = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    tipo = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre


# -----------------------------
# ENTIDAD: COMIDA
# -----------------------------
class Comida(models.Model):
    id_comida = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    calorias = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    proteinas = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    carbohidratos = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    grasas = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    tiempo_preparacion = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    categoria = models.CharField(max_length=50)
    ingredientes = models.ManyToManyField(Ingrediente, through='ComidaIngrediente', related_name='comidas')

    def __str__(self):
        return f"{self.nombre} ({self.categoria})"

    def calorias_totales(self):
        return sum([ci.cantidad * ci.ingrediente.calorias_100g / 100 for ci in self.comidaingrediente_set.all()])


class ComidaIngrediente(models.Model):
    comida = models.ForeignKey(Comida, on_delete=models.CASCADE)
    ingrediente = models.ForeignKey(Ingrediente, on_delete=models.CASCADE)
    cantidad = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"{self.comida.nombre} - {self.ingrediente.nombre} ({self.cantidad}g)"


# -----------------------------
# ENTIDAD: HISTORIAL_USUARIO
# -----------------------------
class HistorialUsuario(models.Model):
    id_historial = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='historiales')
    comida = models.ForeignKey(Comida, on_delete=models.CASCADE, related_name='historiales')
    fecha_consumo = models.DateField(auto_now_add=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    calificacion = models.IntegerField(validators=[MinValueValidator(0)])
    cumplio_meta = models.BooleanField(default=False)

    def __str__(self):
        return f"Historial: {self.usuario.nombre} - {self.comida.nombre}"


# -----------------------------
# ENTIDAD: REGLA_IA
# -----------------------------
class ReglaIA(models.Model):
    id_regla = models.AutoField(primary_key=True)
    condicion = models.TextField()
    accion = models.TextField()
    peso_confianza = models.DecimalField(max_digits=4, decimal_places=2, validators=[MinValueValidator(0)])
    activa = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Regla {self.id_regla}"


# -----------------------------
# ENTIDAD: RECOMENDACION
# -----------------------------
class Recomendacion(models.Model):
    id_recomendacion = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='recomendaciones')
    comida = models.ForeignKey(Comida, on_delete=models.CASCADE, related_name='recomendaciones')
    fecha = models.DateTimeField(auto_now_add=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    puntuacion_efectividad = models.DecimalField(max_digits=4, decimal_places=2, validators=[MinValueValidator(0)])
    feedback_usuario = models.TextField(blank=True, null=True)
    reglas = models.ManyToManyField(ReglaIA, related_name='recomendaciones')

    def __str__(self):
        return f"Recomendación {self.id_recomendacion} para {self.usuario.nombre}"

# -----------------------------
# ENTIDAD: ALIMENTO_EXTERNO (Para guardar datos raspados)
# -----------------------------
class AlimentoExterno(models.Model):
    id_alimento_externo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=255)
    propiedades = models.CharField(max_length=255)
    valores = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"EXT: {self.nombre} ({self.propiedades}: {self.valores} kcal)"