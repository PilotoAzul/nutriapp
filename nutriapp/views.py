from django.shortcuts import render, redirect, get_object_or_404
from .models import Usuario
from django.contrib import messages
from .models import Meta, Usuario, Dieta, UsuarioDieta, Comida
from .forms import ComidaForm
from .utils.recomendador_ia import generar_recomendacion
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test



# -------------------------------
# --- LOGIN ---
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.is_superuser:
                return redirect('/admin/')
            else:
                return redirect('inicio_usuario')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, 'nutriapp_frond/login/login.html')


# --- INICIO DE USUARIO (solo si está logueado) ---
@login_required(login_url='login')
def inicio_usuario(request):
    return render(request, 'nutriapp_frond/login/inicio_usuario.html')


# --- REGISTRO ---
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')  # Debe coincidir con el input name="username"
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if not username:
            messages.error(request, "El nombre de usuario no puede estar vacío.")
            return redirect('registro')

        if password1 != password2:
            messages.error(request, "Las contraseñas no coinciden.")
            return redirect('registro')

        if User.objects.filter(username=username).exists():
            messages.error(request, "El nombre de usuario ya está en uso.")
            return redirect('registro')

        user = User.objects.create_user(username=username, email=email, password=password1)

        # 🔹 Crear automáticamente el registro correspondiente en la tabla nutriapp_usuario
        Usuario.objects.create(
            nombre='paola',
            edad=25,  # valor por defecto temporal
            peso=70,
            altura=170,
            genero='mujer',
            nivel_actividad='Moderado',
            horario_alimentacion='Desconocido',
            preferencias='pizza, pollo frito'
        )

        # 🔹 Iniciar sesión y redirigir
        login(request, user)
        messages.success(request, '¡Registro exitoso!')
        return redirect('inicio_usuario')

    return render(request, 'nutriapp_frond/login/registro_usuario.html')


# --- LOGOUT ---
def logout_view(request):
    logout(request)
    messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('login')

# -------------------------------
# LOGOUT
# -------------------------------
def logout_view(request):
    logout(request)
    messages.success(request, 'Sesión cerrada correctamente.')
    return redirect('login')



# Página principal
def inicio(request):
    # Si el usuario ya inició sesión, lo mandamos a su panel directamente
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('/admin/')
        else:
            return redirect('inicio_usuario')
    return render(request, 'nutriapp_frond/inicio.html')


# -------------------------------
# CRUD USUARIOS
# -------------------------------

def is_admin_or_staff(user):
    return user.is_active and (user.is_superuser or user.is_staff)

# -------------------------------
# CRUD USUARIOS (RESTRINGIDO)
# -------------------------------

@user_passes_test(is_admin_or_staff, login_url='inicio_usuario') # Redirige al inicio si no es admin
def listar_usuarios(request):
    usuarios = Usuario.objects.all()
    # Esta vista ahora solo se ejecutará si el usuario es un administrador
    return render(request, 'nutriapp_frond/usuarios/listar_usuarios.html', {'usuarios': usuarios})


def crear_usuario(request):
    if request.method == 'POST':
        nombre = request.POST['nombre']
        edad = request.POST['edad']
        peso = request.POST['peso']
        altura = request.POST['altura']
        genero = request.POST['genero']
        nivel_actividad = request.POST['nivel_actividad']
        horario_alimentacion = request.POST['horario_alimentacion']
        preferencias = request.POST['preferencias']

        Usuario.objects.create(
            nombre=nombre,
            edad=edad,
            peso=peso,
            altura=altura,
            genero=genero,
            nivel_actividad=nivel_actividad,
            horario_alimentacion=horario_alimentacion,
            preferencias=preferencias
        )
        messages.success(request, "✅ Usuario creado correctamente.")
        return redirect('listar_usuarios')

    return render(request, 'nutriapp_frond/usuarios/crear_usuarios.html')


def editar_usuario(request, id):
    usuario = get_object_or_404(Usuario, id_usuario=id)

    if request.method == 'POST':
        usuario.nombre = request.POST['nombre']
        usuario.edad = request.POST['edad']
        usuario.peso = request.POST['peso']
        usuario.altura = request.POST['altura']
        usuario.genero = request.POST['genero']
        usuario.nivel_actividad = request.POST['nivel_actividad']
        usuario.horario_alimentacion = request.POST['horario_alimentacion']
        usuario.preferencias = request.POST['preferencias']
        usuario.save()

        messages.success(request, "✏️ Usuario editado correctamente.")
        return redirect('listar_usuarios')

    return render(request, 'nutriapp_frond/usuarios/editar_usuarios.html', {'usuario': usuario})


def eliminar_usuario(request, id):
    usuario = get_object_or_404(Usuario, id_usuario=id)
    usuario.delete()
    messages.warning(request, "🗑️ Usuario eliminado.")
    return redirect('listar_usuarios')


# -----------------------------
# CRUD DE METAS
# -----------------------------

@login_required(login_url='login')
def listar_metas(request):
     metas = Meta.objects.filter(usuario_id=4)
     return render(request, 'nutriapp_frond/metas/listar_metas.html', {'metas': metas})




def crear_meta(request):
    usuarios = Usuario.objects.all()

    if request.method == 'POST':
        tipo_meta = request.POST['tipo_meta']
        descripcion = request.POST['descripcion']
        fecha_inicio = request.POST['fecha_inicio']
        fecha_fin = request.POST['fecha_fin']
        usuario_id = request.POST['usuario']

        usuario = Usuario.objects.get(id_usuario=usuario_id)
        Meta.objects.create(
            tipo_meta=tipo_meta,
            descripcion=descripcion,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            usuario=usuario
        )

        messages.success(request, 'Meta creada exitosamente.')
        return redirect('listar_metas')

    return render(request, 'nutriapp_frond/metas/crear_metas.html', {'usuarios': usuarios})


def editar_meta(request, id):
    meta = get_object_or_404(Meta, id_meta=id)
    usuarios = Usuario.objects.all()

    if request.method == 'POST':
        meta.tipo_meta = request.POST['tipo_meta']
        meta.descripcion = request.POST['descripcion']
        meta.fecha_inicio = request.POST['fecha_inicio']
        meta.fecha_fin = request.POST['fecha_fin']
        meta.usuario = Usuario.objects.get(id_usuario=request.POST['usuario'])
        meta.save()

        messages.success(request, 'Meta actualizada correctamente.')
        return redirect('listar_metas')

    return render(request, 'nutriapp_frond/metas/editar_metas.html', {'meta': meta, 'usuarios': usuarios})


def eliminar_meta(request, id):
    meta = get_object_or_404(Meta, id_meta=id)
    meta.delete()
    messages.success(request, 'Meta eliminada con éxito.')
    return redirect('listar_metas')


# -----------------------------
# CRUD DE DIETAS
# -----------------------------

def listar_dietas(request):
    dietas = Dieta.objects.all()
    return render(request, 'nutriapp_frond/dietas/listar_dietas.html', {'dietas': dietas})


def crear_dieta(request):
    usuarios = Usuario.objects.all()

    if request.method == 'POST':
        tipo_dieta = request.POST['tipo_dieta']
        descripcion = request.POST['descripcion']
        usuario_id = request.POST.get('usuario')

        dieta = Dieta.objects.create(
            tipo_dieta=tipo_dieta,
            descripcion=descripcion
        )

        # Relacionar usuario con la dieta
        usuario = Usuario.objects.get(id_usuario=usuario_id)
        UsuarioDieta.objects.create(usuario=usuario, dieta=dieta)

        messages.success(request, 'Dieta creada exitosamente.')
        return redirect('listar_dietas')

    return render(request, 'nutriapp_frond/dietas/crear_dieta.html', {'usuarios': usuarios})


def editar_dieta(request, id):
    dieta = get_object_or_404(Dieta, id_dieta=id)

    if request.method == 'POST':
        dieta.tipo_dieta = request.POST['tipo_dieta']
        dieta.descripcion = request.POST['descripcion']
        dieta.save()
        messages.success(request, 'Dieta actualizada correctamente.')
        return redirect('listar_dietas')

    return render(request, 'nutriapp_frond/dietas/editar_dieta.html', {'dieta': dieta})


def eliminar_dieta(request, id):
    dieta = get_object_or_404(Dieta, id_dieta=id)
    dieta.delete()
    messages.success(request, 'Dieta eliminada con éxito.')
    return redirect('listar_dietas')

# -----------------------------
# CRUD DE COMIDAS
# -----------------------------

def listar_comidas(request):
    comidas = Comida.objects.all()
    return render(request, 'nutriapp_frond/comidas/listar_comidas.html', {'comidas': comidas})


def crear_comida(request):
    if request.method == 'POST':
        form = ComidaForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "✅ Comida registrada correctamente.")
            return redirect('listar_comidas')
    else:
        form = ComidaForm()

    return render(request, 'nutriapp_frond/comidas/crear_comida.html', {'form': form})






def editar_comida(request, id):
    comida = get_object_or_404(Comida, id_comida=id)

    if request.method == 'POST':
        form = ComidaForm(request.POST, instance=comida)
        if form.is_valid():
            form.save()
            messages.success(request, "✏️ Comida actualizada correctamente.")
            return redirect('listar_comidas')
    else:
        form = ComidaForm(instance=comida)

    return render(request, 'nutriapp_frond/comidas/editar_comida.html', {'form': form})



def eliminar_comida(request, id):
    comida = get_object_or_404(Comida, id_comida=id)
    comida.delete()
    messages.warning(request, "🗑️ Comida eliminada.")
    return redirect('listar_comidas')

# -----------------------------
# recomendaciones IA
# -----------------------------

@login_required(login_url='login')
def recomendacion_usuario(request, usuario_id):
    data = generar_recomendacion(usuario_id)
    return render(request, 'nutriapp_frond/recomendador_ia/recomendacion.html', {'data': data})

@login_required
def recomendacion_ia(request):
    try:
        # ⚠️ Cambia 1 por el id_usuario que exista en tu tabla Usuario
        usuario = Usuario.objects.get(id_usuario=1)
        resultado = generar_recomendacion(usuario.id_usuario)
    except Usuario.DoesNotExist:
        resultado = {"error": "No existe un usuario con ese ID."}

    return render(request, "nutriapp_frond/recomendador_ia/recomendacion.html", {"data": resultado})





