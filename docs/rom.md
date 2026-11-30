# Preparação opcional da ROM e do Magisk

O [guia do servidor](../README.md) parte de um Xiaomi Mi 11 **M2011K2G (`venus`) com Evolution X e root**. Se o seu aparelho já tem a build de referência e acesso root, vá direto para a [verificação inicial](../README.md#1-confirmar-a-build-e-o-root).

## Identificar a build de referência

| Componente | Referência |
|---|---|
| ROM | Evolution X 12.2, Android 17, build GApps de 14/09/2026 |
| Identificador | `EvolutionX-17.0-20260914-venus-12.2-Official` |
| Nome do ZIP | `EvolutionX-17.0-20260914-venus-12.2-Official.zip` |

O anúncio da Evolution X confirma essa build. Na consulta de 30/11/2026, o catálogo oficial mostrava outras builds 12.2, mas o download oficial do ZIP exato de 14/09 não pôde ser confirmado. Se você já tem o ZIP oficial dessa data, pode usá-lo com as imagens de recuperação correspondentes. Builds de outras datas, mesmo com o nome 12.2, exigem validar o kernel e os módulos para aquela build. [Anúncio da build de 14/09](https://t.me/evolutionxupdates/9448) · [Catálogo oficial para venus](https://cdn.evolution-x.org/venus/17)

## Instalar a Evolution X, quando necessário

1. Confirme o modelo e o codinome `venus`. Separe o ZIP e as imagens iniciais indicadas nas instruções oficiais da build escolhida. No Mi 11, as instruções da Evolution X listam `boot.img`, `dtbo.img` e `vendor_boot.img`.
2. Faça backup dos dados e confirme que o bootloader está desbloqueado. O desbloqueio e a formatação exigida na instalação limpa podem apagar o armazenamento.
3. Siga as instruções de instalação da Evolution X para iniciar o recovery, formatar os dados quando indicado e instalar o ZIP em **Apply Update → Apply from ADB**. Use o conjunto de imagens da build que você escolheu. [Instruções da Evolution X para o Mi 11](https://evolution-x.org/device/venus)
4. Inicie o Android, confira Wi-Fi e ADB e leia `ro.evolution.build.version` para confirmar a build instalada.

## Obter root na ROM instalada, se necessário

Na configuração de referência, o Magisk foi aplicado à imagem de boot da ROM usada. Use o guia do Magisk para identificar e aplicar o patch à imagem que corresponde à build e ao aparelho. Quando preparar um kernel diferente, mantenha a correspondência entre a imagem de boot, o kernel e os módulos. [Instalação oficial do Magisk](https://topjohnwu.github.io/Magisk/install.html)

Depois de iniciar o Android e autorizar o ADB no Magisk, execute `adb shell su -c id`. Quando o resultado mostrar `uid=0`, siga para a [preparação do kernel e do Docker](../README.md#etapas-da-instalação).
