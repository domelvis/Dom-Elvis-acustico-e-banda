# Dom Elvis — Eventos & Acústico e Banda

Site oficial e painel de produção do projeto, com identidade visual Acoustic Rock & Vintage Prestige, agenda pública, repertório, mídia, press kit e captação de solicitações de orçamento.

## Arquitetura atual

- `django/`: aplicação principal, app `core`, templates compartilhados, static/media e painel Django Admin.
- `flask_service/`: API interna de saúde, notificações de leads, resumo de orçamento e geração de proposta PDF.
- `docker-compose.yml`: PostgreSQL, Django/Gunicorn, Flask/Gunicorn e Nginx na rede privada `backend`.
- `nginx/`: proxy HTTP e publicação dos volumes de arquivos estáticos e mídia.

A página **Locação de equipamentos** fica em `/locacao-de-equipamentos/`. Os itens são cadastrados em **Equipamentos para locação** no Django Admin; a migração adiciona o catálogo informado e nenhum preço/estoque é presumido.

Os nomes dos serviços e volumes Docker existentes foram preservados. Os arquivos enviados pelo Admin para o rider ficam em `django_media`, compartilhado com o Nginx.

## Configuração e execução local com Docker

No PowerShell, na raiz do repositório:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Copie o valor gerado para `SECRET_KEY` no `.env`, defina senhas fortes em `POSTGRES_PASSWORD` e `INTERNAL_SERVICE_TOKEN`, e configure `WHATSAPP_NUMBER` em formato internacional, somente dígitos. Para publicar, configure também `DEBUG=0`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, HTTPS e os cookies seguros.

Suba/reconstrua os serviços:

```powershell
docker compose up --build -d
docker compose ps
docker compose exec web python manage.py migrate --fake-initial --noinput
docker compose exec web python manage.py collectstatic --noinput
docker compose exec web python manage.py test core
docker compose exec web python manage.py createsuperuser
docker compose exec flask-service python -m unittest discover -s . -p "test_*.py"
```

O serviço `web` aplica as migrações e coleta os estáticos ao iniciar; os comandos `migrate` e `collectstatic` acima também podem ser repetidos para validação. A migração inicial usa `--fake-initial` para reconhecer tabelas criadas pelo scaffold anterior, e a migração seguinte amplia esse esquema preservando os dados existentes.

- Site: <http://localhost:8080>
- Administração: <http://localhost:8080/admin/>
- Saúde Django: <http://localhost:8080/health/>
- Saúde Flask (somente na rede Docker): `http://flask-service:5000/health`

Para conferir a consistência das migrações:

```powershell
docker compose exec web python manage.py makemigrations --check --dry-run
```

## Conteúdo e administração

As categorias iniciais de evento, formatos de show e estilos musicais (incluindo Pop, Reggae, Sertanejo e Rock Nacional) são inseridos pelas migrações. Cadastre no Admin:

- datas públicas em **Agenda de shows**, com status confirmado/ingressos/privado e link de ingresso ou mapa;
- músicas, artistas originais, origem nacional/internacional e destaques em **Repertório / setlist**;
- descrições comerciais em **Tipos de evento** e detalhes dos formatos acústico/banda em **Formatos de show**;
- vídeos YouTube/Vimeo, fotos e miniaturas em **Galeria de mídia**; embeds aceitam apenas hosts oficiais e usam o player privacy-enhanced do YouTube;
- release e rider técnico em **Press kit**;
- leads e status de atendimento em **Solicitações de orçamento**.

Depoimentos continuam despublicados até serem aprovados no Admin. Cadastre somente relatos reais autorizados. O formulário exige consentimento para tratar os dados da solicitação.
O rider técnico aceita somente arquivos `.pdf` e é servido como download pelo Nginx.
Os dois vídeos enviados foram cadastrados automaticamente na galeria por migração e podem ser renomeados, reordenados ou desativados em **Galeria de mídia**.

## API Flask privada

O Django usa `FLASK_SERVICE_URL=http://flask-service:5000` e envia o cabeçalho `X-Internal-Token` com `INTERNAL_SERVICE_TOKEN`. Endpoints:

- `GET /`: catálogo dos endpoints.
- `GET /health`: verificação de disponibilidade.
- `POST /internal/lead-notification`: valida e aceita um lead para processamento interno; atualmente registra somente o identificador no log, sem enviar e-mail ou mensagem externa.
- `POST /internal/quote-summary`: gera resumo textual de orçamento.
- `POST /internal/proposal.pdf`: gera proposta PDF.

Os três endpoints internos exigem o token. O botão WhatsApp gera um link com mensagem preenchida; o envio só ocorre após ação do usuário. Integrações de envio automático precisam de um provedor oficial e configuração própria.

Exemplos de payloads JSON:

```json
{
  "lead_id": 42,
  "name": "Nome do contato",
  "event_type": "Corporativo",
  "city_state": "São Paulo / SP"
}
```

Esse formato é usado em `/internal/lead-notification`. Para `/internal/quote-summary`, envie `client_name` e `event_name`; `event_date`, `location`, `format`, `audience_estimate`, `price` e `notes` são opcionais. A resposta contém o campo `summary`. A proposta PDF aceita `client_name` e `event_name` como obrigatórios.

## Frontend e produção

O template base concentra metadados SEO/Open Graph, navegação e rodapé. O Tailwind é carregado via Play CDN para facilitar o scaffold; para produção, compile e versione os estilos e reveja as dependências externas de fontes/imagens. Configure domínio, HTTPS, política de backups e monitoramento antes da publicação.
