# Dom Elvis Acústico Guitar

Plataforma inicial para apresentação comercial, captação de leads e gestão de eventos.

## Arquitetura
- `django/`: aplicação principal, templates, painel administrativo, ORM e regras de negócio.
- `flask_service/`: microsserviço independente para geração de proposta PDF e integração/notificação.
- `postgres`: banco relacional.
- `nginx`: proxy reverso.
- `docker-compose.yml`: ambiente completo.

## Subir localmente
1. Copie `.env.example` para `.env` e altere as senhas/chaves.
2. Execute `docker compose up --build -d`.
3. Crie o superusuário: `docker compose exec web python manage.py createsuperuser`.
4. Acesse `http://localhost:8080` e `http://localhost:8080/admin/`.

## Desenvolvimento
O Tailwind é carregado pelo Play CDN neste scaffold para facilitar a primeira execução. Para produção, compile o CSS com Tailwind CLI e sirva o arquivo estático versionado. Configure `DEBUG=0`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, HTTPS, backups e um `SECRET_KEY` forte antes de publicar.

## Flask
O serviço Flask fica na rede interna Docker em `http://flask-service:5000`. O Django o chama usando `FLASK_SERVICE_URL` e `INTERNAL_SERVICE_TOKEN`. Não exponha o Flask diretamente à internet sem autenticação e rate limiting.

## WhatsApp
O botão de WhatsApp usa `WHATSAPP_NUMBER` em formato internacional, somente dígitos (ex.: 5511999999999). O envio automático de mensagens exige integração oficial com WhatsApp Business Platform ou provedor autorizado; o link `wa.me` apenas abre a conversa.

## Dados de demonstração
Os depoimentos, estatísticas, vídeos e repertório podem ser cadastrados pelo Django Admin. Não publique avaliações fictícias: substitua os exemplos por depoimentos autorizados e verificáveis.
