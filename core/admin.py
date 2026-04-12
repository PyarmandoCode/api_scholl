from django.contrib import admin
from django.utils.html import format_html
from import_export.admin import ExportMixin
from import_export import resources, fields
from .models import (
    Estudiante, Secciones, Grados, Tutores, Profesores,
    Apoderados, Mensajes, Asistencia, aulas_responsables
)

# ---------- FUNCIÓN PARA MOSTRAR FOTO COMO IMAGEN ----------
def mostrar_foto(obj):
    if obj.foto:
        return format_html(
            '<img src="{}" width="50" height="50" style="object-fit: cover; border-radius: 5px;" />',
            obj.foto.url
        )
    return "Sin foto"
mostrar_foto.short_description = 'Foto'

# ---------- RECURSO PARA EXPORTAR ASISTENCIA ----------
class AsistenciaResource(resources.ModelResource):
    estudiante_dni = fields.Field(column_name='DNI', attribute='estudiante', readonly=True)
    estudiante_nombre = fields.Field(column_name='Nombre Completo', readonly=True)
    estudiante_grado = fields.Field(column_name='Grado', readonly=True)
    estudiante_aula = fields.Field(column_name='Aula', readonly=True)

    class Meta:
        model = Asistencia
        fields = ('id', 'fecha_hora', 'estudiante_dni', 'estudiante_nombre', 'estudiante_grado', 'estudiante_aula')
        export_order = ('id', 'fecha_hora', 'estudiante_dni', 'estudiante_nombre', 'estudiante_grado', 'estudiante_aula')

    def dehydrate_estudiante_dni(self, obj):
        return obj.estudiante.dni

    def dehydrate_estudiante_nombre(self, obj):
        return f"{obj.estudiante.nombres} {obj.estudiante.apellido}"

    def dehydrate_estudiante_grado(self, obj):
        return obj.estudiante.grado.Grado if obj.estudiante.grado else ''

    def dehydrate_estudiante_aula(self, obj):
        return obj.estudiante.aula.Seccion if obj.estudiante.aula else ''

# ---------- ADMIN PERSONALIZADO PARA CADA MODELO ----------
class EstudianteAdmin(ExportMixin, admin.ModelAdmin):
    list_display = ('dni', 'nombres', 'apellido', 'grado', 'aula', mostrar_foto)
    search_fields = ('dni', 'nombres', 'apellido')
    list_filter = ('grado', 'aula')

class TutoresAdmin(ExportMixin, admin.ModelAdmin):
    list_display = ('tutor', 'usuario', mostrar_foto)
    search_fields = ('tutor', 'usuario')
    list_filter = ('tutor',)

class ProfesoresAdmin(ExportMixin, admin.ModelAdmin):
    list_display = ('profesor', 'usuario', mostrar_foto)
    search_fields = ('profesor', 'usuario')
    list_filter = ('profesor',)

class ApoderadosAdmin(ExportMixin, admin.ModelAdmin):
    list_display = ('nombre', 'apellido', 'correo', 'whatsapp', 'usuario', 'estado')
    search_fields = ('nombre', 'apellido', 'correo', 'whatsapp', 'usuario')
    list_filter = ('estado',)

class AsistenciaAdmin(ExportMixin, admin.ModelAdmin):
    resource_class = AsistenciaResource
    list_display = ('estudiante', 'estudiante_grado', 'estudiante_aula', 'fecha_hora')
    list_filter = ('estudiante__grado', 'estudiante__aula', 'fecha_hora')
    search_fields = ('estudiante__nombres', 'estudiante__apellido', 'estudiante__dni')

    def estudiante_grado(self, obj):
        return obj.estudiante.grado
    estudiante_grado.short_description = 'Grado'

    def estudiante_aula(self, obj):
        return obj.estudiante.aula
    estudiante_aula.short_description = 'Aula'

# ---------- REGISTRO DE MODELOS ----------
admin.site.register(Estudiante, EstudianteAdmin)
admin.site.register(Tutores, TutoresAdmin)
admin.site.register(Profesores, ProfesoresAdmin)
admin.site.register(Apoderados, ApoderadosAdmin)
admin.site.register(Asistencia, AsistenciaAdmin)
admin.site.register([Secciones, Grados, Mensajes, aulas_responsables])
admin.site.site_header = "VENTURA CCALAMQUI"
admin.site.site_title = "Panel Admin Escolar"
admin.site.index_title = "Bienvenido al Sistema"