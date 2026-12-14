from django.http import Http404
from rest_framework.exceptions import AuthenticationFailed, NotAuthenticated, ParseError
from rest_framework.views import exception_handler
from rest_framework_simplejwt.exceptions import InvalidToken


def manejar_error(exc, context):
    respuesta = exception_handler(exc, context)
    if respuesta is None:
        return None

    if isinstance(exc, Http404):
        respuesta.data['detail'] = 'No se encontró el registro solicitado.'
    elif isinstance(exc, ParseError):
        respuesta.data['detail'] = 'El cuerpo de la solicitud debe ser un JSON válido.'
    elif isinstance(exc, NotAuthenticated):
        respuesta.data['detail'] = 'Debes iniciar sesión y enviar el token de acceso.'
    elif isinstance(exc, InvalidToken):
        respuesta.data['detail'] = 'El token no es válido o ha caducado.'
        for mensaje in respuesta.data.get('messages', []):
            mensaje['message'] = 'Se requiere un token de acceso válido y vigente.'
    elif isinstance(exc, AuthenticationFailed):
        if context['request'].resolver_match.url_name == 'token_obtain_pair':
            respuesta.data['detail'] = 'Credenciales incorrectas o cuenta inactiva.'
        else:
            respuesta.data['detail'] = 'No se pudo verificar la autenticación.'
    return respuesta
