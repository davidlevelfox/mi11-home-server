# Como contribuir

Relatos de outras builds do Mi 11, correções nas instruções e exemplos de diagnóstico ajudam a tornar o guia reproduzível. Comece pelo [README](README.md) e pelo [guia de reprodução](docs/reproducao.md).

## Relatar um teste ou problema

Inclua o contexto abaixo em uma issue ou proposta de alteração. Compartilhe apenas trechos de logs com dados pessoais, endereços privados, nomes de dispositivos e credenciais removidos.

```text
Modelo e codinome:
ROM e data da build:
Kernel (uname -r):
Docker, Compose e driver de armazenamento:
Etapa do guia:
Comando executado (com dados sensíveis substituídos):
Resultado esperado:
Resultado obtido e trecho relevante do log:
Testado em aparelho real ou apenas validado em revisão:
```

Para contribuir com código, descreva o que mudou e como você testou. Para alterações no kernel ou no boot, informe a build exata, quais imagens foram usadas e o que funcionou depois do primeiro boot.

## Usar uma IA para revisar

Compartilhe o link do repositório, a etapa em que você está e o relato acima. Por exemplo:

> Revise minha instalação usando o README, o guia de reprodução e o AGENTS.md. Meu aparelho é um Mi 11 com esta build e esta versão de kernel. Parei nesta etapa com o erro abaixo. Identifique a primeira verificação de leitura que separa as causas prováveis e diga qual resultado devo esperar. Aguarde minha autorização para qualquer alteração no aparelho.

Para uma revisão de código, peça à IA que compare a documentação com os caminhos e comandos dos arquivos versionados. Registre o que foi verificado localmente e o que depende de teste real.
