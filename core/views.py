from django.shortcuts import  render,redirect,get_object_or_404
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from .models import Estudiante,Grados,Secciones,Asistencia,Apoderados,Profesores,Tutores,Mensajes,aulas_responsables
from .serializers import EstudianteSerializer,ApoderadoSerializer,AulaAsignadaSerializer,ProfesorSerializer,TutorSerializer
import pandas as pd
from django.contrib import messages
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from barcode import Code128
from barcode.writer import ImageWriter
from io import BytesIO
from django.http import FileResponse
from reportlab.lib.pagesizes import portrait
import barcode
from datetime import datetime,date, timedelta
import calendar
from django.utils.timezone import make_aware
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
#from .firebase_config import send_push_notification

class BuscarEstudiantePorDni(APIView):
    def get(self, request, dni):
        try:
            estudiante = Estudiante.objects.get(dni=dni)
            serializer = EstudianteSerializer(estudiante)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Estudiante.DoesNotExist:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)

class ActualizarFotoEstudiante(APIView):
    def post(self, request, dni):
        try:
            estudiante = Estudiante.objects.get(dni=dni)
            if 'foto' in request.FILES:
                estudiante.foto = request.FILES['foto']
                estudiante.save()
                return Response({"mensaje": "Foto actualizada correctamente"}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "No se envió ninguna foto"}, status=status.HTTP_400_BAD_REQUEST)
        except Estudiante.DoesNotExist:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)


class RegistrarEstudiante(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        if not request.data:
            return Response({"error": "No se recibieron datos en la solicitud"}, status=status.HTTP_400_BAD_REQUEST)
        
        nombres = request.data.get('nombres')
        apellido = request.data.get('apellido')
        tipodocumento = request.data.get('tipodocumento')
        dni = request.data.get('dni')
        

        # Validar que el DNI esté presente
        if not dni:
            return Response({"error": "El DNI es obligatorio"}, status=status.HTTP_400_BAD_REQUEST)

        # Verificar si el estudiante ya existe
        if Estudiante.objects.filter(dni=dni).exists():
            return Response({"error": "El estudiante ya está registrado"}, status=status.HTTP_400_BAD_REQUEST)

        # Crear un nuevo estudiante
        estudiante = Estudiante(
            nombres=nombres,
            apellido=apellido,
            tipodocumento=tipodocumento,
            dni=dni,
            nombrecompleto=f"{apellido} {nombres}"
        )

        # Si hay una foto en la solicitud, la guardamos
        if 'foto' in request.FILES:
            estudiante.foto = request.FILES['foto']

        # Guardar el estudiante
        estudiante.save()

        # Serializar el estudiante guardado
        serializer = EstudianteSerializer(estudiante)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
class BuscarEstudiantes(APIView):
    def get(self, request):
        # Obtener el parámetro 'apellido' de la consulta
        apellido_parcial = request.query_params.get('apellido', None)

        if not apellido_parcial:
            return Response({"error": "El parámetro 'apellido' es obligatorio"}, status=status.HTTP_400_BAD_REQUEST)

        # Filtrar los estudiantes que coinciden con el apellido parcial
        estudiantes = Estudiante.objects.filter(apellido__icontains=apellido_parcial)

        # Si no se encuentran estudiantes, devolver un mensaje adecuado
        if not estudiantes.exists():
            return Response({"message": "No se encontraron estudiantes con ese apellido."}, status=status.HTTP_404_NOT_FOUND)

        # Serializar los datos de los estudiantes encontrados
        serializer = EstudianteSerializer(estudiantes, many=True)

        return Response(serializer.data, status=status.HTTP_200_OK)

    
class TestPostView(APIView):
    def post(self, request):
        # Solo devolver los datos recibidos
        print("Datos recibidos:", request.data)
        return Response({"message": "Solicitud POST exitosa", "data": request.data}, status=status.HTTP_200_OK)    
    

class RegistrarApoderado(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        if not request.data:
            return Response({"error": "No se recibieron datos"}, status=status.HTTP_400_BAD_REQUEST)

        nombre = request.data.get('nombre')
        apellido = request.data.get('apellido')
        correo = request.data.get('correo')
        whatsapp = request.data.get('whatsapp')
        usuario = request.data.get('usuario')
        contraseña = request.data.get('contraseña')

        errores = {}

        if not correo or not usuario:
            errores["general"] = "El correo y el usuario son obligatorios"

        if Apoderados.objects.filter(correo=correo).exists():
            errores["correo"] = "Este correo ya está registrado"

        if whatsapp and Apoderados.objects.filter(whatsapp=whatsapp).exists():
            errores["whatsapp"] = "Este número de WhatsApp ya está registrado"

        if Apoderados.objects.filter(usuario=usuario).exists():
            errores["usuario"] = "Este nombre de usuario ya está en uso"

        if errores:
            return Response(errores, status=status.HTTP_400_BAD_REQUEST)

        apoderado = Apoderados(
            nombre=nombre,
            apellido=apellido,
            correo=correo,
            whatsapp=whatsapp,
            usuario=usuario,
            contraseña=contraseña
        )
        apoderado.save()

        serializer = ApoderadoSerializer(apoderado)
        return Response({
            "mensaje": "Registro exitoso del apoderado",
            "apoderado": serializer.data
        }, status=status.HTTP_201_CREATED)
    
class LoginApoderado(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        usuario = request.data.get('usuario')
        contraseña = request.data.get('contraseña')
        tokenfirebase = request.data.get('tokenfirebase')

        # Validar que ambos campos estén presentes
        if not usuario or not contraseña:
            return Response({"error": "Usuario y contraseña son obligatorios"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            apoderado = Apoderados.objects.get(usuario=usuario, contraseña=contraseña)
        except Apoderados.DoesNotExist:
            return Response({"error": "Credenciales incorrectas"}, status=status.HTTP_401_UNAUTHORIZED)
        
        # 🔹 Guardar token de firebase
        if tokenfirebase:
            apoderado.tokenfirebase = tokenfirebase
            apoderado.save()

        # Si se encuentra, serializamos y devolvemos todos los datos
        serializer = ApoderadoSerializer(apoderado)
        return Response({
            "mensaje": "Login exitoso",
            "apoderado": serializer.data
        }, status=status.HTTP_200_OK)


class BuscarEstudiantePorDni(APIView):
    def get(self, request, dni):
        try:
            estudiante = Estudiante.objects.get(dni=dni)
            serializer = EstudianteSerializer(estudiante)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Estudiante.DoesNotExist:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        
class RegistrarApoderadoEstudiante(APIView):
    def post(self, request):
        apoderado_id = request.data.get('apoderado_id')
        dni = request.data.get('dni')

        try:
            apoderado = Apoderados.objects.get(id=apoderado_id)
        except Apoderados.DoesNotExist:
            return Response({"error": "Apoderado no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        estudiante = Estudiante.objects.filter(dni=dni).first()
        if not estudiante:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        # ✅ Verificamos si ya tiene un apoderado asignado
        if estudiante.apoderado is not None:
            return Response(
                {"error": f"{estudiante.nombrecompleto} ya tiene un apoderado asignado"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Asociamos el apoderado
        estudiante.apoderado = apoderado
        estudiante.save()

        return Response(
            {"mensaje": "Estudiante registrado con éxito", "estudiante": estudiante.nombrecompleto},
            status=status.HTTP_200_OK
        )
    
class ListarEstudiantesApoderado(APIView):
    def get(self, request, apoderado_id):
        try:
            apoderado = Apoderados.objects.get(id=apoderado_id)
        except Apoderados.DoesNotExist:
            return Response({"error": "Apoderado no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        estudiantes = Estudiante.objects.filter(apoderado=apoderado)

        data = []
        for est in estudiantes:
            data.append({
                "nombrecompleto": est.nombrecompleto,
                "dni": est.dni,
                "grado": est.grado.Grado,
                "aula": est.aula.Seccion,
                "foto": est.foto.url if est.foto else "",
                "codigo_qr": est.codigo_qr.url if est.codigo_qr else "",
            })

        return Response(data, status=status.HTTP_200_OK)    
    
# class VerAsistenciaPorDniAPIView(APIView):
#     def get(self, request, dni):
#         try:
#             estudiante = Estudiante.objects.get(dni=dni)
#         except Estudiante.DoesNotExist:
#             return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)

#         hoy = datetime.now().date()

#         # Mapea nombres en español
#         DIAS_ES = {
#             "Monday": "Lunes",
#             "Tuesday": "Martes",
#             "Wednesday": "Miércoles",
#             "Thursday": "Jueves",
#             "Friday": "Viernes",
#         }

#         asistencia_estudiante = []
#         dias_agregados = 0
#         dias_revisados = 0

#         # Revisa hacia atrás hasta acumular 7 días hábiles (lunes a viernes)
#         while dias_agregados < 7 and dias_revisados < 14:  # Máximo 2 semanas de búsqueda por seguridad
#             dia_actual = hoy - timedelta(days=dias_revisados)
#             nombre_dia = dia_actual.strftime("%A")

#             if nombre_dia in DIAS_ES:
#                 asistio = Asistencia.objects.filter(
#                     estudiante=estudiante,
#                     fecha_hora__date=dia_actual
#                 ).exists()

#                 asistencia_estudiante.append({
#                     "dia": DIAS_ES[nombre_dia],
#                     "fecha": dia_actual.strftime("%Y-%m-%d"),
#                     "estado": "✅" if asistio else "❌"
#                 })
#                 dias_agregados += 1

#             dias_revisados += 1

#         # Ordena cronológicamente (del más antiguo al más reciente)
#         asistencia_estudiante.reverse()

#         data = {
#             "nombrecompleto": estudiante.nombrecompleto,
#             "dni": estudiante.dni,
#             "grado": estudiante.grado.Grado,
#             "aula": estudiante.aula.Seccion,
#             "asistencias": asistencia_estudiante
#         }

#         return Response(data, status=status.HTTP_200_OK)

class VerAsistenciaPorDniAPIView(APIView):
    def get(self, request, dni):
        try:
            estudiante = Estudiante.objects.get(dni=dni)
        except Estudiante.DoesNotExist:
            return Response({"error": "Estudiante no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        hoy = datetime.now().date()

        DIAS_ES = {
            "Monday": "Lun",
            "Tuesday": "Mar",
            "Wednesday": "Mie",
            "Thursday": "Jue",
            "Friday": "Vie",
        }

        asistencia_estudiante = []
        dias_agregados = 0
        dias_revisados = 0

        while dias_agregados < 7 and dias_revisados < 14:
            dia_actual = hoy - timedelta(days=dias_revisados)
            nombre_dia = dia_actual.strftime("%A")

            if nombre_dia in DIAS_ES:
                asistencia = Asistencia.objects.filter(
                    estudiante=estudiante,
                    fecha_hora__date=dia_actual
                ).first()

                if asistencia:
                    estado = "✅"
                    hora = asistencia.fecha_hora.strftime("%H:%M:%S") if asistencia.fecha_hora else "--"
                else:
                    estado = "❌"
                    hora = "--"

                asistencia_estudiante.append({
                    "dia": DIAS_ES[nombre_dia],
                    "fecha": dia_actual.strftime("%Y-%m-%d"),
                    "estado": estado,
                    "hora": hora
                })

                dias_agregados += 1

            dias_revisados += 1

        asistencia_estudiante.reverse()

        data = {
            "nombrecompleto": estudiante.nombrecompleto,
            "dni": estudiante.dni,
            "grado": estudiante.grado.Grado if estudiante.grado else "",
            "aula": estudiante.aula.Seccion if estudiante.aula else "",
            "asistencias": asistencia_estudiante
        }

        return Response(data, status=status.HTTP_200_OK)
    
class EnviarMensajeAPIView(APIView):
    def post(self, request):
        titulo = request.data.get("titulo")
        contenido = request.data.get("contenido")
        tipo_emisor = request.data.get("tipo_emisor")
        emisor_id = request.data.get("emisor_id")
        apoderado_id = request.data.get("apoderado_id")
        profesor_id = request.data.get("profesor_id")
        tutor_id = request.data.get("tutor_id")

        if not titulo or not contenido or not tipo_emisor or not emisor_id:
            return Response({"error": "Faltan datos obligatorios"}, status=status.HTTP_400_BAD_REQUEST)

        mensaje = Mensajes(titulo=titulo,contenido=contenido, tipo_emisor=tipo_emisor, emisor_id=emisor_id)

        # Si el receptor es un profesor
        if profesor_id:
            try:
                profesor = Profesores.objects.get(id=profesor_id)
                mensaje.profesor = profesor
            except Profesores.DoesNotExist:
                return Response({"error": "Profesor no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        # Si el receptor es un tutor
        if tutor_id:
            try:
                tutor = Tutores.objects.get(id=tutor_id)
                mensaje.tutor = tutor
            except Tutores.DoesNotExist:
                return Response({"error": "Tutor no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        #  Si el receptor es un apoderado
        if apoderado_id:
            try:
                apoderado = Apoderados.objects.get(id=apoderado_id)
                mensaje.apoderado = apoderado
            except Apoderados.DoesNotExist:
                return Response({"error": "Apoderado no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        mensaje.save()

        return Response({
            "mensaje": "Mensaje enviado correctamente",
            "id": mensaje.id,
            "fecha": mensaje.fecha,
            "titulo": mensaje.titulo,
            "contenido": mensaje.contenido
        }, status=status.HTTP_201_CREATED)


class MarcarMensajeLeidoAPIView(APIView):
    def post(self, request, mensaje_id):
        try:
            mensaje = Mensajes.objects.get(id=mensaje_id)
            mensaje.leido = True
            mensaje.save()
            return Response({"mensaje": "Mensaje marcado como leído"}, status=status.HTTP_200_OK)
        except Mensajes.DoesNotExist:
            return Response({"error": "Mensaje no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        

class MensajesRecibidosApoderadoAPIView(APIView):
    def get(self, request, apoderado_id):
        try:
            apoderado = Apoderados.objects.get(id=apoderado_id)
        except Apoderados.DoesNotExist:
            return Response({"error": "Apoderado no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        mensajes = Mensajes.objects.filter(
            apoderado=apoderado,
            tipo_emisor__in=['profesor', 'tutor']
        ).order_by('-fecha')

        data = []

        for mensaje in mensajes:
            emisor_nombre = None
            emisor_foto = None

            if mensaje.tipo_emisor == 'profesor' and mensaje.profesor:
                emisor_nombre = mensaje.profesor.profesor
                emisor_foto = mensaje.profesor.foto.url if mensaje.profesor.foto else None
            elif mensaje.tipo_emisor == 'tutor' and mensaje.tutor:
                emisor_nombre = mensaje.tutor.tutor
                emisor_foto = mensaje.tutor.foto.url if mensaje.tutor.foto else None
            elif mensaje.tipo_emisor == 'apoderado' and mensaje.apoderado:
                emisor_nombre = f"{mensaje.apoderado.nombre} {mensaje.apoderado.apellido}"
                emisor_foto = mensaje.apoderado.foto.url if mensaje.apoderado.foto else None

            data.append({
                "id": mensaje.id,
                "titulo": mensaje.titulo,
                "contenido": mensaje.contenido,
                "fecha": mensaje.fecha.strftime("%Y-%m-%d %H:%M"),
                "tipo_emisor": mensaje.tipo_emisor,
                "emisor_id": mensaje.emisor_id,
                "emisor_nombre": emisor_nombre,
                "leido": mensaje.leido,
                "respuesta": mensaje.respuesta,
                "foto": emisor_foto
            })

        return Response(data, status=status.HTTP_200_OK)
    


class ResponderMensajeAPIView(APIView):
    def post(self, request, mensaje_id):
        try:
            mensaje = Mensajes.objects.get(id=mensaje_id)
        except Mensajes.DoesNotExist:
            return Response({"error": "Mensaje no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        respuesta = request.data.get("respuesta", None)

        # Si se proporciona una respuesta no vacía, se guarda
        if respuesta is not None and respuesta.strip():
            mensaje.respuesta = respuesta.strip()

        # Siempre marcar como leído, con o sin respuesta
        mensaje.leido = True
        mensaje.save()

        return Response({"mensaje": "Mensaje actualizado correctamente"}, status=status.HTTP_200_OK)
    

class EditarApoderado(APIView):
    permission_classes = [AllowAny]

    def put(self, request, apoderado_id):
        apoderado = get_object_or_404(Apoderados, id=apoderado_id)

        # Obtener datos del request
        nombre = request.data.get('nombre')
        apellido = request.data.get('apellido')
        correo = request.data.get('correo')
        whatsapp = request.data.get('whatsapp')
        usuario = request.data.get('usuario')
        contraseña = request.data.get('contraseña')

        errores = {}

        # Validaciones (evitando validar contra sí mismo)
        if correo and Apoderados.objects.filter(correo=correo).exclude(id=apoderado_id).exists():
            errores["correo"] = "Este correo ya está registrado"

        if whatsapp and Apoderados.objects.filter(whatsapp=whatsapp).exclude(id=apoderado_id).exists():
            errores["whatsapp"] = "Este número de WhatsApp ya está registrado"

        if usuario and Apoderados.objects.filter(usuario=usuario).exclude(id=apoderado_id).exists():
            errores["usuario"] = "Este nombre de usuario ya está en uso"

        if errores:
            return Response(errores, status=status.HTTP_400_BAD_REQUEST)

        # Actualizar los campos
        apoderado.nombre = nombre if nombre else apoderado.nombre
        apoderado.apellido = apellido if apellido else apoderado.apellido
        apoderado.correo = correo if correo else apoderado.correo
        apoderado.whatsapp = whatsapp if whatsapp else apoderado.whatsapp
        apoderado.usuario = usuario if usuario else apoderado.usuario
        apoderado.contraseña = contraseña if contraseña else apoderado.contraseña
        apoderado.save()

        serializer = ApoderadoSerializer(apoderado)
        return Response({
            "mensaje": "Apoderado actualizado correctamente",
            "apoderado": serializer.data
        }, status=status.HTTP_200_OK)

class ObtenerApoderado(APIView):
    permission_classes = [AllowAny]

    def get(self, request, apoderado_id):
        apoderado = get_object_or_404(Apoderados, id=apoderado_id)
        serializer = ApoderadoSerializer(apoderado)
        return Response(serializer.data)
    

class ObtenerAulasResponsables(APIView):
    permission_classes = [AllowAny]

    def get(self, request, tipo, responsable_id):
        if tipo == 'profesor':
            responsable = get_object_or_404(Profesores, id=responsable_id)
            aulas = aulas_responsables.objects.filter(profesor=responsable)
        elif tipo == 'tutor':
            responsable = get_object_or_404(Tutores, id=responsable_id)
            aulas = aulas_responsables.objects.filter(tutor=responsable)
        else:
            return Response({"error": "Tipo no válido. Usa 'profesor' o 'tutor'."}, status=400)

        serializer = AulaAsignadaSerializer(aulas, many=True)
        return Response(serializer.data)

class EstudiantesPorGradoSeccion(APIView):
    def get(self, request):
        grado_id = request.GET.get('grado')
        seccion_id = request.GET.get('seccion')

        if not grado_id or not seccion_id:
            return Response({"error": "Debe proporcionar grado y seccion"}, status=status.HTTP_400_BAD_REQUEST)

        estudiantes = Estudiante.objects.filter(
            grado_id=grado_id,
            aula_id=seccion_id
        ).order_by('apellido')  # Ordenar por apellido

        serializer = EstudianteSerializer(estudiantes, many=True)
        return Response(serializer.data)        



class MensajesRecibidosProfesorTutorAPIView(APIView):
    def get(self, request, tipo_usuario, usuario_id):
        if tipo_usuario not in ['profesor', 'tutor']:
            return Response({"error": "Tipo de usuario inválido"}, status=status.HTTP_400_BAD_REQUEST)

        # Obtener el receptor: profesor o tutor
        if tipo_usuario == 'profesor':
            try:
                receptor = Profesores.objects.get(id=usuario_id)
                mensajes = Mensajes.objects.filter(profesor=receptor)
            except Profesores.DoesNotExist:
                return Response({"error": "Profesor no encontrado"}, status=status.HTTP_404_NOT_FOUND)
        else:
            try:
                receptor = Tutores.objects.get(id=usuario_id)
                mensajes = Mensajes.objects.filter(tutor=receptor)
            except Tutores.DoesNotExist:
                return Response({"error": "Tutor no encontrado"}, status=status.HTTP_404_NOT_FOUND)

        # Filtrar solo mensajes que tengan una respuesta
        mensajes = mensajes.exclude(respuesta__isnull=True).exclude(respuesta__exact='').order_by('-fecha')

        data = []

        for mensaje in mensajes:
            emisor_nombre = None
            emisor_foto = None

            if mensaje.tipo_emisor == 'profesor' and mensaje.profesor:
                emisor_nombre = mensaje.profesor.profesor
                emisor_foto = mensaje.profesor.foto.url if mensaje.profesor.foto else None

            elif mensaje.tipo_emisor == 'tutor' and mensaje.tutor:
                emisor_nombre = mensaje.tutor.tutor
                emisor_foto = mensaje.tutor.foto.url if mensaje.tutor.foto else None

            elif mensaje.apoderado_id:  # Si el mensaje fue enviado por un apoderado
                apoderado = mensaje.apoderado
                emisor_nombre = apoderado.nombre
                emisor_foto = apoderado.foto.url if apoderado.foto else None

            data.append({
                "id": mensaje.id,
                "titulo": mensaje.titulo,
                "contenido": mensaje.contenido,
                "fecha": mensaje.fecha.strftime("%Y-%m-%d %H:%M"),
                "tipo_emisor": mensaje.tipo_emisor,
                "emisor_id": mensaje.emisor_id,
                "emisor_nombre": emisor_nombre,
                "leido": mensaje.leido,
                "respuesta": mensaje.respuesta,
                "foto": emisor_foto,
                "respondido_por": f"{mensaje.apoderado.nombre} {mensaje.apoderado.apellido}" if mensaje.apoderado else None
            })

        return Response(data, status=status.HTTP_200_OK)
    
class LoginProfesorTutorAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        usuario = request.data.get('usuario')
        contraseña = request.data.get('contraseña')
        tipo_usuario = request.data.get('tipo_usuario')

        if not usuario or not contraseña or not tipo_usuario:
            return Response({"error": "Todos los campos son obligatorios"}, status=status.HTTP_400_BAD_REQUEST)

        if tipo_usuario == "profesor":
            try:
                profesor = Profesores.objects.get(usuario=usuario, contraseña=contraseña)
                serializer = ProfesorSerializer(profesor)
                return Response({
                    "mensaje": "Login exitoso (profesor)",
                    "usuario": serializer.data,
                    "tipo": "profesor"
                }, status=status.HTTP_200_OK)
            except Profesores.DoesNotExist:
                return Response({"error": "Credenciales incorrectas para Profesor"}, status=status.HTTP_401_UNAUTHORIZED)

        elif tipo_usuario == "tutor":
            try:
                tutor = Tutores.objects.get(usuario=usuario, contraseña=contraseña)
                serializer = TutorSerializer(tutor)
                return Response({
                    "mensaje": "Login exitoso (Auxiliar)",
                    "usuario": serializer.data,
                    "tipo": "tutor"
                }, status=status.HTTP_200_OK)
            except Tutores.DoesNotExist:
                return Response({"error": "Credenciales incorrectas para Auxiliar"}, status=status.HTTP_401_UNAUTHORIZED)

        else:
            return Response({"error": "Tipo de usuario inválido"}, status=status.HTTP_400_BAD_REQUEST)

"""
TEST PARA ENVIAR MENSAJES PUSH DE FCM VIA TOKEN
"""    
# Inicializar Firebase solo una vez
# import firebase_admin
# from firebase_admin import credentials, messaging
# from django.conf import settings

# if not firebase_admin._apps:
#     cred = credentials.Certificate(settings.FIREBASE_KEY_PATH)
#     firebase_admin.initialize_app(cred)

# @csrf_exempt
# def send_notification_view(request):
#     if request.method == "POST":
#         try:
#             data = json.loads(request.body)
#         except json.JSONDecodeError:
#             return JsonResponse({"error": "JSON inválido"}, status=400)

#         token = data.get("token")
#         titulo = data.get("titulo", "Sin título")
#         mensaje = data.get("mensaje", "")

#         if not token:
#             return JsonResponse({"error": "Falta el token"}, status=400)

#         try:
#             # Mensaje mixto: notification + data
#             message = messaging.Message(
#                 notification=messaging.Notification(
#                     title=titulo,
#                     body=mensaje
#                 ),
#                 data={
#                     "titulo": titulo,
#                     "mensaje": mensaje
#                 },
#                 token=token,
#                 android=messaging.AndroidConfig(
#                     priority="high",
#                     notification=messaging.AndroidNotification(
#                         sound="default",
#                         channel_id="fcm_default_channel",
#                         priority="max"
#                     )
#                 )
#             )

#             response = messaging.send(message)
#             return JsonResponse({"success": True, "firebase_response": response})

#         except Exception as e:
#             return JsonResponse({"error": str(e)}, status=500)

#     return JsonResponse({"error": "Método no permitido"}, status=405)
"""
Esta es la Parte del Frontend
"""
def index(request):
    template_name="Index.html"
    return render(request,template_name)

def Alumnos_listado(request):
    alumnos = Estudiante.objects.all()
    context = {
        "alumnos": alumnos,
    }
    template_name = "Listado_alumnos.html"
    return render(request, template_name, context) 

def actualizar_data_secciones(request):
    template_name="Listado_alumnos.html"
    if request.method == 'POST' and request.FILES.get('archivo'):
        archivo = request.FILES['archivo']
        try:
            df = pd.read_excel(archivo)
            actualizados = 0
            no_encontrados = []

            for index, fila in df.iterrows():
                dni = str(fila[3]).strip()
                nombre_grado = str(fila[1]).strip()
                nombre_aula = str(fila[2]).strip()

                try:
                    alumno = Estudiante.objects.get(dni=dni)
                    grado = Grados.objects.filter(Grado__iexact=nombre_grado).first()
                    aula = Secciones.objects.filter(Seccion__iexact=nombre_aula).first()

                    if grado and aula:
                        alumno.grado = grado
                        alumno.aula = aula
                        alumno.save()
                        actualizados += 1
                    else:
                        no_encontrados.append(dni)
                except Estudiante.DoesNotExist:
                    no_encontrados.append(dni)

            messages.success(request, f'{actualizados} alumnos actualizados.')
            if no_encontrados:
                messages.warning(request, f'DNIs no encontrados o grado/aula inválidos: {", ".join(no_encontrados[:10])}...')
        except Exception as e:
            messages.error(request, f'Error al procesar el archivo: {e}')

        return redirect('actualizar_data_secciones')

    return render(request, template_name)

def Editar_alumnos(request,id):
    alumno=Estudiante.objects.get(id=id)
    grados = Grados.objects.all()
    secciones=Secciones.objects.all()
    context = {
        "grados": grados,
        "secciones": secciones,
        "alumno":alumno
    }
    template_name="Editar_alumnos.html"
    return render(request,template_name,context)

def generar_carnet_pdf(request, alumno_id):
    alumno = Estudiante.objects.get(id=alumno_id)

    # Tamaño vertical del carné: 54 mm x 85.6 mm
    CARD_WIDTH = 54 * mm
    CARD_HEIGHT = 85.6 * mm
    carnet = canvas.Canvas(BytesIO(), pagesize=(CARD_WIDTH, CARD_HEIGHT))

    # Fondo claro
    carnet.setFillColorRGB(0.95, 0.95, 0.95)
    carnet.rect(0, 0, CARD_WIDTH, CARD_HEIGHT, fill=1)

    # Borde externo rojo (más grueso)
    margen_rojo = 1 * mm
    carnet.setStrokeColorRGB(1, 0, 0)  # rojo
    carnet.setLineWidth(3)
    carnet.rect(
        margen_rojo,
        margen_rojo,
        CARD_WIDTH - 2 * margen_rojo,
        CARD_HEIGHT - 2 * margen_rojo,
        fill=0,
        stroke=1
    )

    # Borde interno azul
    margen_azul = 3.5 * mm
    carnet.setStrokeColorRGB(0, 0, 1)  # azul
    carnet.setLineWidth(2)
    carnet.rect(
        margen_azul,
        margen_azul,
        CARD_WIDTH - 2 * margen_azul,
        CARD_HEIGHT - 2 * margen_azul,
        fill=0,
        stroke=1
    )

    center_x = CARD_WIDTH / 2

    # Foto centrada
    if alumno.foto:
        foto_path = alumno.foto.path
        foto_width = 30 * mm
        foto_height = 30 * mm
        carnet.drawImage(
            foto_path,
            center_x - foto_width / 2,
            CARD_HEIGHT - foto_height - 10 * mm,
            width=foto_width,
            height=foto_height
        )

    # Texto centrado en negro
    carnet.setFillColorRGB(0, 0, 0)
    carnet.setFont("Helvetica-Bold", 7.5)
    carnet.drawCentredString(center_x, CARD_HEIGHT - 45 * mm, f"{alumno.nombres} {alumno.apellido}")
    carnet.drawCentredString(center_x, CARD_HEIGHT - 49 * mm, f"DNI: {alumno.dni}")
    carnet.drawCentredString(center_x, CARD_HEIGHT - 53 * mm, f"Grado: {alumno.grado}")
    carnet.drawCentredString(center_x, CARD_HEIGHT - 57 * mm, f"Aula: {alumno.aula}")

    # Código de barras centrado
    barcode_class = barcode.get_barcode_class('code128')
    codigo = barcode_class(str(alumno.dni), writer=ImageWriter())
    barcode_buffer = BytesIO()
    codigo.write(barcode_buffer)
    barcode_buffer.seek(0)

    barcode_img = ImageReader(barcode_buffer)
    carnet.drawImage(
        barcode_img,
        center_x - (40 * mm) / 2,
        5 * mm,
        width=40 * mm,
        height=10 * mm
    )

    # Finalizar PDF
    carnet.showPage()
    output = carnet.getpdfdata()
    buffer = BytesIO(output)
    buffer.seek(0)

    return FileResponse(buffer, as_attachment=True, filename='carnet.pdf')

def Alumnos_asistencias(request):
    asistencia = Asistencia.objects.all().order_by('-fecha_hora')
    grados = Grados.objects.all()
    secciones = Secciones.objects.all()

    fecha_str = request.GET.get('fecha')
    if not fecha_str:
        fecha_str = date.today().strftime('%Y-%m-%d')  # <- usa la fecha actual si no hay filtro

    grado = request.GET.get('grado')
    seccion = request.GET.get('seccion')

    # Filtrado por grado
    if grado:
        asistencia = asistencia.filter(estudiante__grado__id=grado)

    # Filtrado por sección (asegúrate del campo correcto: seccion, letra, etc.)
    if seccion:
        asistencia = asistencia.filter(estudiante__aula__Seccion__iexact=seccion)  # Cambia "seccion" según tu modelo

    # Filtrado por fecha
    try:
        fecha_obj = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        asistencia = asistencia.filter(fecha_hora__date=fecha_obj)
    except ValueError:
        pass

    context = {
        "asistencia": asistencia,
        "grados": grados,
        "secciones": secciones,
        "fecha_selected": fecha_str,
        "grado_selected": grado,
        "seccion_selected": seccion,
    }

    return render(request, "Asistencias_Diarias.html", context)
