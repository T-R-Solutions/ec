# Conferência semântica de impacto

Exemplos descartáveis para inspeção da regra da etapa 8; não são mudanças da aplicação.
A classificação é uma conclusão da revisão destes diffs e suas premissas explícitas,
não um detector automático baseado na extensão do arquivo.

## Refatoração interna de Vue

```diff
--- a/FixtureCard.vue
+++ b/FixtureCard.vue
@@
-const label = computed(() => props.item.name)
+const itemName = computed(() => props.item.name)
@@
-<span>{{ label }}</span>
+<span>{{ itemName }}</span>
```

Superfície considerada: texto do cartão. O valor, markup, classes e estilos continuam
iguais para o mesmo input. Decisão: `Impacto de layout: não — renomeia referência
interna preservando texto e estrutura renderizados`. Não exige AC visual pelo escopo
do diff; se a observação revelar diferença, a declaração precisa ser corrigida.

## Token compartilhado sem arquivo CSS

```diff
--- a/fixture-tokens.ts
+++ b/fixture-tokens.ts
@@
-export const spacing = { panelGap: '8px' }
+export const spacing = { panelGap: '32px' }
```

Premissa da fixture: `panelGap` alimenta o espaçamento entre painéis da tela do projeto.
Superfície considerada: composição dos painéis e seu reflow. A distância muda de 8 para
32 pixels; a ausência de CSS editado não preserva o layout. Corrigir a declaração
inicial “não” para `Impacto de layout: sim — painéis e reflow da tela de projeto`.
Acrescentar um AC visual sobre espaçamento/reflow conforme a regra aplicável, listar
seu ID em `ACs visuais` e conferir qualificação antes do aceite. Sem qualificação:
“aceite visual bloqueado — retomar com sessão isolada qualificada e nova evidência
renderizada dos painéis”. O AC continua UNVERIFIED e a implementação independente
pode seguir. Não usar NOT APPLICABLE para dispensar esse parecer.
