# Projeto Final: Luxury Wheels - Gestão de Frota

Este é o projeto final para o curso de Python da Tokio School, desenvolvido por Warny Palhares. A aplicação consiste num sistema de gestão de frota para uma empresa de aluguer de veículos, permitindo o controlo completo sobre veículos, clientes e reservas.

## Funcionalidades principais

- Sistema de Login para acesso à aplicação (login: admin | senha: admin123).
- Registo, edição e remoção de veículos, clientes e reservas (CRUD completo).
- Dashboard com alertas para revisão (5 dias), legalização (15 dias) e stock da frota.
- Estado "em manutenção" nos veículos, que impede novos alugueres.
- Cálculo automático do valor da reserva com base nas datas e no valor diária do veículo.
- Exportação de dados para Excel, CSV e PDF (com layout inteligente).
- Gráfico básico da quantidade de veículos por categoria.
- Pesquisa e filtros em cada secção.

## Estrutura da Base de Dados

A aplicação utiliza uma base de dados SQLite3 (`luxury_wheels.db`) para armazenar todas as informações. A estrutura da base de dados, ou os seus metadados, está organizada em quatro tabelas principais, detalhadas abaixo.

---

### Tabela: `utilizadores`

**Propósito:** Armazena as credenciais de acesso para os utilizadores do sistema de gestão.

| Nome da Coluna | Tipo de Dado | Propósito |
| :--- | :--- | :--- |
| `id` | INTEGER | Identificador único do utilizador. |
| `nome_utilizador`| TEXT | Nome de utilizador para o login (único). |
| `palavra_passe` | TEXT | Password de acesso. |
| `nome_completo` | TEXT | Nome completo do utilizador para exibição. |
| `nivel_acesso` | TEXT | Nível de permissão no sistema (ex: 'admin'). |

---

### Tabela: `veiculos`

**Propósito:** Armazena o inventário completo dos veículos da frota. Contém detalhes técnicos, datas de manutenção e o estado atual de cada veículo.

| Nome da Coluna | Tipo de Dado | Propósito |
| :--- | :--- | :--- |
| `id` | INTEGER | Identificador único de cada veículo. |
| `tipo` | TEXT | Tipo do veículo (ex: "Carro", "Mota"). |
| `marca` | TEXT | A marca do veículo (ex: "Toyota"). |
| `modelo` | TEXT | O modelo específico do veículo (ex: "Corolla"). |
| `ano` | INTEGER | O ano de fabrico do veículo. |
| `placa` | TEXT | Matrícula única do veículo. |
| `categoria` | TEXT | Categoria de aluguer (ex: "Económico", "Silver", "Gold"). |
| `status` | TEXT | Estado atual do veículo ("Disponível", "Alugado", "Em Manutenção"). |
| `data_ultima_revisao` | TEXT | Data da última revisão efetuada (AAAA-MM-DD). |
| `data_proxima_revisao`| TEXT | Data agendada para a próxima revisão (AAAA-MM-DD). |
| `data_ultima_legalizacao`| TEXT | Data da última legalização do veículo (AAAA-MM-DD). |
| `data_proxima_legalizacao`| TEXT | Data agendada para a próxima legalização (AAAA-MM-DD). |
| `quantidade_pessoas`| INTEGER| Capacidade máxima de passageiros do veículo. |
| `imagem_url` | TEXT | URL para uma imagem do veículo. |
| `valor_diaria` | REAL | Custo do aluguer do veículo por dia (€). |

---

### Tabela: `clientes`

**Propósito:** Armazena os dados pessoais e de contacto dos clientes.

| Nome da Coluna | Tipo de Dado | Propósito |
| :--- | :--- | :--- |
| `id` | INTEGER | Identificador único de cada cliente. |
| `nome_completo` | TEXT | Nome completo do cliente. |
| `nif` | TEXT | Número de Identificação Fiscal (NIF) do cliente. |
| `telefone` | TEXT | Número de telefone de contacto. |
| `email` | TEXT | Endereço de email de contacto. |

---

### Tabela: `reservas`

**Propósito:** Regista todas as operações de aluguer, relacionando um cliente a um veículo.

| Nome da Coluna | Tipo de Dado | Propósito |
| :--- | :--- | :--- |
| `id` | INTEGER | Identificador único de cada reserva. |
| `id_cliente` | INTEGER | Chave estrangeira que referencia o `id` da tabela `clientes`. |
| `id_veiculo` | INTEGER | Chave estrangeira que referencia o `id` da tabela `veiculos`. |
| `data_inicio` | TEXT | Data de início do aluguer (AAAA-MM-DD). |
| `data_fim` | TEXT | Data de fim do aluguer (AAAA-MM-DD). |
| `valor_total` | REAL | Custo total da reserva em euros (€). |
| `status_reserva` | TEXT | Estado da reserva (ex: "Ativa", "Cancelada", "Concluída"). |
| `forma_pagamento` | TEXT | Método utilizado para o pagamento. |