# CÓDIGO ATUALIZADO PARA: backend/api/authentication.py

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.settings import api_settings
from django.utils.translation import gettext_lazy as _
from rest_framework import HTTP_HEADER_ENCODING

class CustomJWTAuthentication(JWTAuthentication):
    """
    Um autenticador personalizado que:
    1. Lê o token do header 'x-auth-token' (definido em settings.py).
    2. NÃO espera um prefixo (como 'Bearer').
    3. Corrige o bug do 'authenticate_header' (para erros 401) 
       quando 'AUTH_HEADER_TYPES' está vazio.
    """

    def get_raw_token(self, header):
        """
        Substitui o método original para ler o token diretamente do header,
        já que o nosso frontend não envia um prefixo (ex: 'Bearer').
        """
        # A 'header' que recebemos aqui já é o valor puro do 'x-auth-token'
        # graças ao nosso método 'get_header' modificado.
        return header # Simplesmente retorna o conteúdo do header

    def get_header(self, request):
        """
        Substituído para ler o header 'HTTP_X_AUTH_TOKEN'
        e retornar o seu valor diretamente.
        """
        header = request.META.get(api_settings.AUTH_HEADER_NAME)

        if header is None:
            return None

        # O método original esperava um prefixo e dividia.
        # Nós apenas retornamos o valor bruto, codificado.
        return header.encode(HTTP_HEADER_ENCODING)

    def authenticate_header(self, request):
        """
        Este método é chamado quando a autenticação falha (para gerar um erro 401).
        A nossa configuração de 'AUTH_HEADER_TYPES = ()' quebra o método original.
        Esta versão corrigida retorna None se não houver tipos de header.
        """
        if not api_settings.AUTH_HEADER_TYPES:
            return None
        
        # Se por acaso AUTH_HEADER_TYPES for definido no futuro, ele funcionará
        return f'{api_settings.AUTH_HEADER_TYPES[0]} realm="api"'