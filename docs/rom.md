# Preparação opcional da ROM e do Magisk

O [guia do servidor](../README.md) parte de um Xiaomi Mi 11 **M2011K2G (`venus`) com Evolution X e root**. Se o seu aparelho já tem a build de referência e acesso root, vá direto para a [verificação inicial](../README.md#1-confirmar-a-build-e-o-root).

## Identificar a build de referência

| Componente | Referência |
|---|---|
| ROM | Evolution X 12.2, Android 17, build GApps de 14/09/2026 |
| Identificador | `EvolutionX-17.0-20260914-venus-12.2-Official` |
| Nome do ZIP | `EvolutionX-17.0-20260914-venus-12.2-Official.zip` |
| Tamanho | 3.720.153.437 bytes |
| SHA-256 | `bfedc4dcb113b8c64c4fb257880c8d4d6dee4aa317f607c77c305f40a3e938f7` |

O tamanho e o SHA-256 da cópia usada neste projeto coincidem com o manifesto publicado pela Evolution X. O download estava indisponível no endereço oficial na checagem de 30/11/2026, quando o servidor retornou **HTTP 404**. [Manifesto oficial da build de 14/09](https://github.com/Evolution-X/OTA/blob/163ab0cfa8043496b2b0b5e8c6bd07f4bafd5f19/builds/venus.json) · [Endereço original do ZIP](https://cdn.evolution-x.org/venus/17/EvolutionX-17.0-20260914-venus-12.2-Official.zip/download)

Se você já tem o ZIP dessa data, compare o SHA-256 antes de usá-lo com as imagens de recuperação correspondentes.

```sh
shasum -a 256 EvolutionX-17.0-20260914-venus-12.2-Official.zip
```

## Extrair as imagens da build de referência

Com o [payload-dumper-go](https://github.com/ssut/payload-dumper-go/releases) disponível no `PATH`, execute a partir da raiz do repositório. O extrator confirma o SHA-256 do ZIP e grava as imagens em uma pasta nova no computador.

```sh
sh kernel/extract-reference-images.sh \
  EvolutionX-17.0-20260914-venus-12.2-Official.zip \
  imagens-venus-20260914
```

A saída inclui `boot.img`, `dtbo.img`, `vendor_boot.img`, `vendor_dlkm.img` e `vbmeta.img`. Guarde as imagens extraídas como referência da própria build e siga a seleção de partições nas instruções oficiais ao instalar.

## Usar uma build diferente

O catálogo da Evolution X lista outras builds oficiais para `venus`. O pacote do kernel Docker deste projeto foi preparado especificamente para **14/09/2026**. A build de **23/09/2026** respondeu no CDN na checagem de 30/11/2026. O kernel original tem a mesma revisão e configuração da build de referência. Os metadados internos dos pacotes OTA indicam hashes diferentes para `boot`, `vendor_boot` e `vendor_dlkm`. A build de 23/09 é uma candidata à adaptação e ainda aguarda testes de boot e Docker no aparelho. [Catálogo oficial para venus](https://cdn.evolution-x.org/venus/17) · [Manifesto oficial da build de 23/09](https://github.com/Evolution-X/OTA/blob/c378a1fa3687a8b9b51b09cecef8fc3968fc3d9a/builds/venus.json)

Para adaptar a instalação, parta das imagens originais e das fontes correspondentes à build escolhida. Confira a configuração do kernel e a compatibilidade dos módulos antes de montar `boot.img`, `vendor_boot.img` e `vendor_dlkm.img` para essa build. Separe os arquivos originais para recuperação e valide o boot, o Wi-Fi, o armazenamento, o ADB e a execução de contêineres no aparelho. [Guia de reprodução e diagnóstico](reproducao.md#1-identificar-a-build-e-preparar-o-kernel)

## Instalar a Evolution X, quando necessário

1. Confirme o modelo e o codinome `venus`. Separe o ZIP e as imagens iniciais indicadas nas instruções oficiais da build escolhida. No Mi 11, as instruções da Evolution X listam `boot.img`, `dtbo.img` e `vendor_boot.img`.
2. Faça backup dos dados e confirme que o bootloader está desbloqueado. O desbloqueio e a formatação exigida na instalação limpa podem apagar o armazenamento.
3. Siga as instruções de instalação da Evolution X para iniciar o recovery, formatar os dados quando indicado e instalar o ZIP em **Apply Update → Apply from ADB**. Use o conjunto de imagens da build que você escolheu. [Instruções da Evolution X para o Mi 11](https://evolution-x.org/device/venus)
4. Inicie o Android, confira Wi-Fi e ADB e leia `ro.evolution.build.version` para confirmar a build instalada.

## Obter root na ROM instalada, se necessário

Na configuração de referência, o Magisk foi aplicado à imagem de boot da ROM usada. Use o guia do Magisk para identificar e aplicar o patch à imagem que corresponde à build e ao aparelho. Quando preparar um kernel diferente, mantenha a correspondência entre a imagem de boot, o kernel e os módulos. [Instalação oficial do Magisk](https://topjohnwu.github.io/Magisk/install.html)

Depois de iniciar o Android e autorizar o ADB no Magisk, execute `adb shell su -c id`. Quando o resultado mostrar `uid=0`, siga para a [preparação do kernel e do Docker](../README.md#etapas-da-instalação).
