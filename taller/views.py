from django.db import transaction
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from .serializers import (
    ClienteSerializer,
    CategoriaServicioSerializer,
    VehiculoSerializer,
    OrdenTrabajoSerializer,
)


def lista(request, queryset, serializer_class):
    if request.method == 'GET':
        serializer = serializer_class(queryset, many=True)
        return Response(serializer.data)

    serializer = serializer_class(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save()

    return Response(serializer.data, status=status.HTTP_201_CREATED)


def detalle(request, queryset, serializer_class, pk):
    registro = get_object_or_404(queryset, pk=pk)

    if request.method == 'GET':
        serializer = serializer_class(registro)
        return Response(serializer.data)

    if request.method in ('PUT', 'PATCH'):
        serializer = serializer_class(
            registro,
            data=request.data,
            partial=request.method == 'PATCH',
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    try:
        with transaction.atomic():
            registro.delete()
    except ProtectedError:
        return Response(
            {'detail': 'No se puede eliminar el registro porque tiene órdenes de trabajo vinculadas.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return Response(
        {'detail': 'Registro eliminado correctamente.'},
        status=status.HTTP_200_OK,
    )


@api_view(['GET', 'POST'])
def clientes_list(request):
    return lista(
        request,
        Cliente.objects.order_by('id'),
        ClienteSerializer,
    )


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def cliente_detalle(request, pk):
    return detalle(
        request,
        Cliente.objects.all(),
        ClienteSerializer,
        pk,
    )


@api_view(['GET', 'POST'])
def categorias_list(request):
    queryset = CategoriaServicio.objects.order_by('id')
    activa = request.query_params.get('activa')

    if request.method == 'GET' and activa is not None:
        activa = activa.lower()

        if activa not in ('true', 'false', '1', '0'):
            return Response(
                {'activa': 'Usa true, false, 1 o 0.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        queryset = queryset.filter(activa=activa in ('true', '1'))

    return lista(request, queryset, CategoriaServicioSerializer)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def categoria_detalle(request, pk):
    return detalle(
        request,
        CategoriaServicio.objects.all(),
        CategoriaServicioSerializer,
        pk,
    )


@api_view(['GET', 'POST'])
def vehiculos_list(request):
    return lista(
        request,
        Vehiculo.objects.select_related('propietario').order_by('id'),
        VehiculoSerializer,
    )


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def vehiculo_detalle(request, pk):
    return detalle(
        request,
        Vehiculo.objects.select_related('propietario'),
        VehiculoSerializer,
        pk,
    )


@api_view(['GET', 'POST'])
def ordenes_list(request):
    return lista(
        request,
        OrdenTrabajo.objects.select_related(
            'vehiculo', 'categoria'
        ).order_by('id'),
        OrdenTrabajoSerializer,
    )


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def orden_detalle(request, pk):
    return detalle(
        request,
        OrdenTrabajo.objects.select_related('vehiculo', 'categoria'),
        OrdenTrabajoSerializer,
        pk,
    )
