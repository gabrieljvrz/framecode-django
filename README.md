# 🎬 FrameCode — Plataforma de Avaliações de Filmes

![Status do Projeto](https://img.shields.io/badge/status-conclu%C3%ADdo-brightgreen)
![Licença](https://img.shields.io/badge/licen%C3%A7a-ISC-blue)

## 📖 Sobre o Projeto

O **FrameCode** é uma plataforma WEB completa e funcional para amantes de cinema. O projeto, que começou como uma aplicação frontend com persistência de dados no `localStorage`, evoluiu para uma solução full-stack robusta. Agora, a aplicação conta com um backend próprio, banco de dados para armazenar informações de usuários e suas interações, e uma API RESTful para gerenciar todos os dados da aplicação.

A plataforma permite que os usuários se cadastrem, façam login, explorem filmes populares, busquem por títulos e outros usuários, visualizem detalhes completos e, o mais importante, compartilhem suas opiniões através de avaliações com notas de 0 a 5 estrelas.

## 🔥 Funcionalidades

- **Autenticação de Usuários**: Sistema completo de cadastro e login com senhas criptografadas e autenticação baseada em tokens (JWT).
- **Exploração de Filmes**: Listagem de filmes populares consumindo a API do [TMDb](https://www.themoviedb.org/).
- **Busca Abrangente**: Pesquise por filmes e também por outros usuários cadastrados na plataforma.
- **Detalhes de Filmes**: Visualize informações detalhadas como sinopse, capa, elenco, gênero e data de lançamento.
- **Sistema de Avaliações (Reviews)**: Crie, edite e exclua suas próprias avaliações sobre os filmes.
- **Média de Notas**: O sistema calcula e exibe a média das avaliações de cada filme.
- **Perfil de Usuário**: Visualize e edite seu perfil, incluindo a possibilidade de trocar a foto de avatar.
- **Filmes Favoritos**: Adicione e gerencie uma lista de seus filmes favoritos.
- **Responsividade**: Interface adaptável para uma ótima experiência em dispositivos móveis.

## 🧪 Tecnologias Utilizadas

Este projeto foi construído com as seguintes tecnologias:

#### **Frontend**
- **HTML5**
- **CSS3**
- **JavaScript (Vanilla)**
- **API do TMDb**: Para busca e listagem de informações sobre os filmes.

#### **Backend**
- **Python**: Linguagem de programação
- **Django**: Framework web full-stack
- **Django REST Framework**: Para construção da API RESTful
- **SQLite**: Banco de dados relacional para armazenamento de dados
- **djangorestframework-simplejwt**: Para geração e validação de tokens JWT
- **Django Password Hashing**: Sistema nativo de criptografia de senhas
- **django-cors-headers**: Para permitir requisições de diferentes origens (CORS)
- **Django File Uploads**: Sistema nativo para upload de arquivos (foto de perfil dos usuários)
