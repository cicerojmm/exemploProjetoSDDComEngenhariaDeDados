# Fluxo SDD do projeto

O ciclo de referência é **Brainstorm → Plan → Design → Build → Test → Deploy → Maintain**. É um fluxo de trabalho, não uma sequência de documentos obrigatórios em toda alteração. Brainstorm, Design, Deploy e Maintain são condicionais; Plan, Build e Test se aplicam conforme a mudança, com profundidade proporcional ao risco.

## Etapas e gates

| Etapa | Quando aplicar | Saída mínima | Gate para avançar |
|---|---|---|---|
| **Brainstorm** | Ideia nova, objetivo ambíguo, problema sem solução acordada ou alternativas relevantes | problema, usuários/consumidores, objetivo, restrições e opções | problema e resultado desejado compreendidos; sem necessidade de formalizar para tarefa já clara |
| **Plan** | Toda mudança que altera artefatos do projeto | escopo, critérios de aceite, dependências, riscos e sequência de trabalho | critérios de aceite claros e escopo revisável |
| **Design** | Mudança de arquitetura, segurança, contrato/schema, interface entre componentes, IaC ou decisão técnica com trade-off | especificações atualizadas, desenho/contrato e ADR quando necessário | solução atende aos critérios e compatibilidades relevantes estão identificadas |
| **Build** | Toda mudança implementável | código, configuração ou documentação necessária, rastreável à spec | implementação cobre o escopo e não introduz desvio não registrado |
| **Test** | Toda mudança; nível definido pelo risco e tipo de artefato | evidência de validação: testes, lint, parse, plano ou revisão manual pertinente | critérios de aceite verificados; falhas e limites registrados |
| **Deploy** | Quando a solicitação inclui publicação ou entrega em ambiente | artefato versionado, plano/rollback e aprovação exigida pelo ambiente | checks aprovados e autorização para o ambiente alvo |
| **Maintain** | Após mudança implantada ou quando se altera comportamento operacional | owner, observabilidade, runbook, correções e revisão de dívida/ADR quando aplicável | operação tem responsável e caminho de diagnóstico/rollback apropriado |

## Caminhos proporcionais

### Correção pequena ou mudança de documentação

Pular Brainstorm. Fazer Plan breve (intenção e aceite), Build e Test proporcional. Design só entra se a correção revelar uma decisão estrutural. Deploy e Maintain só entram se houver publicação/impacto operacional.

### Mudança de produto ou pipeline sem decisão estrutural

Brainstorm se o problema estiver aberto; Plan com critérios; Build e Test. Design pode ser incorporado ao Plan quando não houver novos contratos, riscos ou trade-offs.

### Mudança arquitetural, de segurança ou de infraestrutura

Brainstorm para avaliar opções, Plan, Design formal e ADR quando houver decisão duradoura. Build e Test incluem validações estáticas e revisão de impacto. Deploy requer plano, rollback e autorização do ambiente; Maintain inclui observabilidade e documentação operacional.

### Ideia exploratória

Brainstorm e Plan podem terminar em uma proposta sem Build. Registre explicitamente a decisão de não implementar ou as perguntas que faltam; não force etapas de deploy/manutenção.

## Artefatos para mudanças relevantes

Para uma iniciativa que atravessa mais de uma etapa ou envolve mais de um componente, copie [`specs/changes/template.md`](changes/template.md) para `specs/changes/<id-curto>.md`. Para uma alteração pequena, o PR pode conter o Plan e as evidências diretamente, sem arquivo de mudança dedicado.

As especificações permanentes continuam em `specs/`; `specs/changes/` registra o trabalho em andamento e seu rastro. ADR registra decisões arquiteturais duradouras, não o passo a passo de implementação.
