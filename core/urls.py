from django.urls import path
from .views import BuscarEstudiantePorDni, ActualizarFotoEstudiante,RegistrarEstudiante,TestPostView,BuscarEstudiantes,index,Alumnos_listado,actualizar_data_secciones,Editar_alumnos,generar_carnet_pdf,Alumnos_asistencias,RegistrarApoderado,LoginApoderado,BuscarEstudiantePorDni, RegistrarApoderadoEstudiante,ListarEstudiantesApoderado,VerAsistenciaPorDniAPIView,EnviarMensajeAPIView,MarcarMensajeLeidoAPIView,MensajesRecibidosApoderadoAPIView,ResponderMensajeAPIView,EditarApoderado,ObtenerApoderado,ObtenerAulasResponsables,EstudiantesPorGradoSeccion,MensajesRecibidosProfesorTutorAPIView,LoginProfesorTutorAPIView#send_notification_view

urlpatterns = [
    path('estudiante/<str:dni>/', BuscarEstudiantePorDni.as_view(), name='buscar_estudiante'),
    path('estudiante/<str:dni>/foto/', ActualizarFotoEstudiante.as_view(), name='actualizar_foto_estudiante'),
    path('registrar/', RegistrarEstudiante.as_view(), name='registrar_estudiante'),
    path('buscar/', BuscarEstudiantes.as_view(), name='buscar_estudiante'),
    path('test-post/', TestPostView.as_view(), name='test_post'),
    path('index_home/', index,name="index_home"),
    path('listado_alumnos/', Alumnos_listado,name="listado_alumnos"),
    path('actualizar-data/', actualizar_data_secciones, name='actualizar_data_secciones'),
    path('Editar_alumnos/<str:id>/', Editar_alumnos, name='Editar_alumnos'),
    path('alumno/<int:alumno_id>/carnet/', generar_carnet_pdf, name='generar_carnet'),
    path('listado_asistencias/', Alumnos_asistencias,name="listado_asistencias"),
    path('registrar_apoderado/', RegistrarApoderado.as_view(), name='registrar_apoderado'),
    path('login_apoderado/', LoginApoderado.as_view(), name='login_apoderado'),
    path('buscar_estudiante/<str:dni>/', BuscarEstudiantePorDni.as_view(), name='buscar_estudiante'),
    path('registrar_estudiante_apoderado/', RegistrarApoderadoEstudiante.as_view(), name='registrar_estudiante_apoderado'),
    path('listar_estudiante_apoderado/<int:apoderado_id>/', ListarEstudiantesApoderado.as_view(), name='listar_estudiante_apoderado'),
    path('ver_asistencia/<str:dni>/', VerAsistenciaPorDniAPIView.as_view(), name='ver_asistencia'),
    path('enviar_mensaje/', EnviarMensajeAPIView.as_view(), name='enviar_mensaje'),
    path('marcar_leido/<int:mensaje_id>/', MarcarMensajeLeidoAPIView.as_view(), name='marcar_mensaje_leido'),
    path('mensajes_recibidos_apoderado/<int:apoderado_id>/', MensajesRecibidosApoderadoAPIView.as_view()),
    path("mensajes_responder/<int:mensaje_id>/", ResponderMensajeAPIView.as_view(),name="mensajes_responder"),
    path('mostrar_apoderado/<int:apoderado_id>/', ObtenerApoderado.as_view(),name="mostrar_apoderado"),
    path('editar_apoderado/<int:apoderado_id>/', EditarApoderado.as_view(), name='editar_apoderado'),
    path('aulas_responsables/<str:tipo>/<int:responsable_id>/', ObtenerAulasResponsables.as_view(), name='aulas_responsables'),
    path('estudiantes_grado_seccion/', EstudiantesPorGradoSeccion.as_view(), name='estudiantes_grado_seccion'),
    path('mensajes_recibidos_tutor_prof/<str:tipo_usuario>/<int:usuario_id>/', MensajesRecibidosProfesorTutorAPIView.as_view()),
    path('login_usuario_profesor/', LoginProfesorTutorAPIView.as_view(), name='login_usuario_profesor'),
    # path("send/", send_notification_view, name="send_notification"),
    
]


#http://127.0.0.1:8000/api/registrar/
#http://127.0.0.1:8000/api/buscar/?apellido=RUIZ
#http://127.0.0.1:8000/api/registrar-apoderado/ #body #formdata
#http://127.0.0.1:8000/api/buscar_estudiante/72999666 
#http://127.0.0.1:8000/api/login_apoderado/ 
#http://127.0.0.1:8000/api/listar_estudiante_apoderado/ 
#http://127.0.0.1:8000/api/enviar_mensaje/ 