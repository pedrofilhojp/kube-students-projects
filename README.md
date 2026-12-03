# 1. Atividade Avaliativa – Deploy de Aplicação em Kubernetes
Esta atividade visa compreender e praticar como utilizar os principais componentes do kubernetes para realizar o deploy de uma aplicação que contém Backend, Frontend e armazenamento persistente em um banco de dados.

## 1.1 Objetivo
Desafiar os alunos a realizar o deploy completo de uma aplicação fullstack (React + Flask + PostgreSQL) em um cluster Kubernetes, garantindo:

- Alta disponibilidade;
- Parâmetros de aplicação via ConfigMap e Secrets;
- Persistência de dados do banco;
- Comunicação via IngressController NGINX.

## 1.2 Tecnologias envolvidas
Kubernetes (Kind)
- **Frontend:**	Deployment + Service (ClusterIP)
- **Backend:**	Deployment + Service (ClusterIP)
- **PostgreSQL:**	StatefulSet + Service (ClusterIP) + PVC
- **Ingress:**	Ingress + IngressClass (nginx)
- **Configuração:**	ConfigMap para vars dos containers
- **Armazenamento:** PVC (PersistentVolumeClaim)
- **Segurança:** Secrets para credenciais do banco

## 1.3 Descrição da Aplicação
A aplicação consiste em:
- Frontend (React): consumindo a API via variável de ambiente.
- Backend (Flask): expõe endpoints REST (GET e POST) para mensagens.
- Banco de dados PostgreSQL: para persistência de mensagens.

![alt text](assets/image.png)

## 1.4 Requisitos de Configuração 

### 1.4.1. Deploy em Kubernetes
- Utilize `Deployment` para os pods do **frontend e backend**, garantindo réplicas para alta disponibilidade (mínimo de 2 réplicas).
- Utilize `StatefulSet` para o PostgreSQL.
- Garanta que os pods da aplicação fiquem em um **namespace específico** e o banco de dados em **outro namespace**.

> **Desafio**: Usar [PostgreSQL HA com Patroni ou Helm chart] para deploy (mais avançado).

### 1.4.2. Ingress Controller
- Configure o acesso externo à aplicação via NGINX IngressController.
- Os endpoints devem ser acessíveis por caminhos como:
```text
http://<domínio ou IP>/  → frontend
http://<domínio ou IP>/api/ → backend
```
> **Desafio**: Configurar certificados TLS no Ingress que podem ser integrados via cert-manager

### 1.4.3. Volumes Persistentes
- O banco de dados deve utilizar um PersistentVolumeClaim.
- Deve ser possível reiniciar o cluster sem perda de dados.

### 1.4.4. ConfigMap e Secrets
As seguintes variáveis devem vir de um **ConfigMap**:

- Para o backend Flask:
    - DB_HOST
    - DB_PORT
    - DB_NAME
    - API_HOST
    - API_PORT

E como **Secret**, devem vir:
- Para o backend Flask:
    - DB_USER
    - DB_PASSWORD

- Para o banco Postgres:
    - POSTGRES_USER
    - POSTGRES_PASSWORD
    - POSTGRES_DB

### 1.4.5. Configuração do Frontend

O frontend é configurado pelo arquivo `Projeto01/frontend/.env`, que tem uma única variável:

| Variável | Descrição |
| --- | --- |
| `VITE_API_URL` | URL base da API, usada pelo navegador do usuário para chamar `/api/mensagens` |

O Vite lê o `.env` **durante o build** e grava o valor no JavaScript gerado. Por isso:

- depois de alterar o `.env`, é preciso gerar a imagem de novo (`docker compose build frontend` ou `docker build`);
- uma variável de ambiente ou um ConfigMap no container/pod do frontend **não** altera a URL usada pelo app.

O valor depende de onde a aplicação roda:

| Ambiente | Valor no `.env` | Motivo |
| --- | --- | --- |
| Docker Compose | `VITE_API_URL=http://localhost:5000` | O backend fica publicado na porta 5000 do host |
| Kubernetes com Ingress | `VITE_API_URL=` (vazio) | O frontend chama `/api/...` no mesmo domínio, e o Ingress encaminha para o backend |
| Kubernetes com domínio próprio | `VITE_API_URL=http://<domínio>` | Ex.: `http://meuapp.local`. O Ingress deve responder nesse domínio |

Observações:

- Não use o nome do Service ou do container (ex.: `http://backend:5000`). A chamada é feita pelo navegador do usuário, que não resolve nomes internos do Docker ou do Kubernetes.
- Se a variável for removida do `.env`, o app usa `http://localhost:5000` como padrão.

Exemplo para o Kubernetes:

```bash
# Projeto01/frontend/.env
VITE_API_URL=

# gerar e publicar a imagem
docker build -t <usuario-dockerhub>/frontend:latest Projeto01/frontend
docker push <usuario-dockerhub>/frontend:latest
```


## 1.5 Resumo dos Requisitos
| Recurso |	Detalhes|
|--|--|
|Backend Flask|	Deployment com 2+ réplicas, Service tipo ClusterIP|
|Frontend React| Deployment com 2+ réplicas, Service tipo ClusterIP|
|Banco PostgreSQL| Deployment ou StatefulSet com PVC|
|Configuração| ConfigMap com variáveis da aplicação|
|Senhas/usuários| Secret com DB_USER e DB_PASSWORD|
|Comunicação externa| IngressController nginx com regras / e /api|
|Volume Persistente| PVC para dados do PostgreSQL|
|Alta disponibilidade| Réplicas mínimas para frontend/backend|

# 2. O que deve ser entregue (Entregáveis do Projeto)

Cada grupo deve entregar os seguintes artefatos organizados em um repositório no github:

```plaintext
projeto-k8s-deploy/
├── README.md                        # Instruções de execução
├── frontend/
│   └── deployment.yaml              # Deployment + Service do React
├── backend/
│   ├── deployment.yaml              # Deployment + Service do Flask
│   └── configmap.yaml               # ConfigMap com variáveis de ambiente
├── database/
│   ├── statefulset.yaml             # StatefulSet ou Deployment do PostgreSQL
│   ├── pvc.yaml                     # PVC para volume persistente
│   └── secret.yaml                  # Secret com credenciais
├── ingress/
│   └── ingress.yaml                 # Regras de Ingress para acesso externo
└── namespace.yaml
```
Também devem utilizar o `dockerhub` com repositório **público** para armazenar as imagens da aplicação de frontend e backend que serão utilizados nos PODs do kubernetes.

## 2.1 Funcionalidades obrigatórias

1. Deploy completo da aplicação (frontend + backend + banco de dados)
2. Uso correto de ConfigMap e Secret para configurar variáveis da aplicação
3. IngressController configurado para expor o frontend e backend via rota /api/
4. Volume persistente para PostgreSQL, com PVC separado
5. Alta disponibilidade com pelo menos 2 réplicas para frontend e backend
6. Aplicação funcional após o deploy (acessível no browser e armazenando dados)

## 2.3 Instruções no README.md
O README.md deve conter:
- Integrantes da equipe
- Objetivo do projeto
- Passos para aplicar os arquivos (kubectl apply)
- Endereço de acesso esperado via Ingress (ex: http://localhost ou domínio simulado)
- Descrição breve da arquitetura

## 2.4 Critérios de Avaliação (Pontuação)
Serão realiza perguntas em cima dos seguintes temas e verificado o funcionamento correto do deploy da aplicação:

| Critério | Pontuação |
| --- |  --- |
| Deploy funcional de todos os componentes |  \_\_\_ / 30 |
| Uso correto de ConfigMap e Secret | \_\_\_ / 15 |
| Configuração adequada do IngressController |  \_\_\_ / 15 |
| Volume persistente para o PostgreSQL |  \_\_\_ / 15 |
| Alta disponibilidade (réplicas ≥ 2 frontend/backend) | \_\_\_ / 1,0 |
| Documentação (README claro e funcional) | \_\_\_ / 10 |
| Organização, boas práticas e clareza dos arquivos | \_\_\_ / 05 |
| Bonus: readiness/liveness probes, tls, ... | \_\_\_ / 10 |

Nota máxima: 100,0 pontos

Bonus: até 10 adicional

# 3. Dicas para os Alunos
- Testem localmente com **Docker Compose** antes de subir para o Kubernetes.
- Usem **kubectl port-forward** para testar backend e frontend separadamente.
- Documentem tudo com prints e comandos. Simples e direto.
