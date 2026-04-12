from rest_framework import serializers
from .models import Estudiante,Apoderados,aulas_responsables,Profesores,Tutores

class EstudianteSerializer(serializers.ModelSerializer):
    aula = serializers.CharField(source='aula.Seccion', read_only=True)
    apoderado_id = serializers.IntegerField(source='apoderado.id', read_only=True)
    apoderado_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Estudiante
        fields = [
            'id', 'matricula', 'nombres', 'apellido', 'nombrecompleto',
            'tipodocumento', 'dni', 'sexo', 'foto', 'codigo_qr',
            'fecha_nacimiento', 'nacionalidad', 'grado', 'aula',
            'apoderado_id', 'apoderado_nombre'
        ]

    def get_apoderado_nombre(self, obj):
        if obj.apoderado:
            return f"{obj.apoderado.nombre} {obj.apoderado.apellido}"
        return ""


class ApoderadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Apoderados
        fields = '__all__'

     
class AulaAsignadaSerializer(serializers.ModelSerializer):
    grado = serializers.CharField(source='idgrado.Grado')
    seccion = serializers.CharField(source='idseccion.Seccion')
    idgrado = serializers.IntegerField(source='idgrado.id')
    idseccion = serializers.IntegerField(source='idseccion.id')

    class Meta:
        model = aulas_responsables
        fields = ['idgrado', 'grado', 'idseccion', 'seccion']        

class ProfesorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profesores
        fields = '__all__'

class TutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tutores
        fields = '__all__'        
        
