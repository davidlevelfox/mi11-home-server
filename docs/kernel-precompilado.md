# Kernel pré-compilado para a Evolution X de 14/09/2026

O pacote da release permite gerar as três imagens do kernel com suporte ao Docker em um computador com macOS ou Linux. A montagem usa o ZIP original da ROM e Python, sem compilador. [Release `venus-20260914-docker.1`](https://github.com/davidlevelfox/mi11-home-server/releases/tag/venus-20260914-docker.1)

> [!WARNING]
> Use este conjunto somente no Xiaomi Mi 11 global **M2011K2G (`venus`)** com **`EvolutionX-17.0-20260914-venus-12.2-Official`** instalada. Gravar imagens da build errada, misturar módulos ou gravar no slot errado pode impedir o boot (brick). A instalação e qualquer adaptação para outra build são por conta e risco de quem as realiza. Os responsáveis pelo projeto não se responsabilizam por danos ou perda de dados.

O download do ZIP da build de referência estava indisponível no endereço oficial na checagem de **30/11/2026** (HTTP 404). A montagem requer uma cópia local desse ZIP. Outras builds exigem imagens preparadas para a ROM escolhida e testes no aparelho. [Identificação do ZIP](rom.md#identificar-a-build-de-referência) · [Adaptação para outra build](rom.md#usar-uma-build-diferente)

## Montar as imagens no computador

Além do ZIP, você precisa de Python 3.11 ou mais recente, `payload-dumper-go` no `PATH` e espaço para extrair a ROM e montar as imagens. Use a revisão deste repositório marcada com a tag da release.

1. Confirme o [modelo, a build e o root](../README.md#1-confirmar-a-build-e-o-root) com o aparelho ligado. Registre o slot ativo com `adb shell getprop ro.boot.slot_suffix`. Guarde o ZIP e faça backup dos seus dados.
2. Baixe `venus-20260914-docker.tar.gz` e `SHA256SUMS` na release. Rode `shasum -a 256 venus-20260914-docker.tar.gz` e compare com a linha correspondente em `SHA256SUMS`.
3. A partir da raiz do repositório, com o ZIP e o pacote disponíveis no diretório atual, execute:

   ```sh
   sh kernel/extract-reference-images.sh \
     EvolutionX-17.0-20260914-venus-12.2-Official.zip imagens-originais
   tar -xzf venus-20260914-docker.tar.gz
   python3 kernel/assemble-venus-20260914.py \
     imagens-originais venus-20260914-docker imagens-docker
   (cd imagens-docker && shasum -a 256 -c SHA256SUMS)
   ```

O script confirma os hashes de origem e de saída. A pasta `imagens-docker` é criada quando as três imagens passam pela verificação. Guarde `imagens-originais` para recuperação. A montagem foi validada byte a byte no computador contra os artefatos da compilação de referência.

## Preparar a instalação

- Use as três imagens da mesma release em conjunto e no mesmo slot. `boot.img` contém o kernel, `vendor_boot.img` contém os módulos do ramdisk e `vendor_dlkm.img` contém os módulos da partição lógica.
- Para manter o root, aplique o Magisk no próprio aparelho à nova `imagens-docker/boot.img`. Guarde a imagem resultante junto de `vendor_boot.img` e `vendor_dlkm.img`. [Guia oficial do Magisk](https://topjohnwu.github.io/Magisk/install.html)
- Antes de gravar, confirme o bootloader desbloqueado, o slot ativo e o procedimento de recuperação da ROM. `boot` e `vendor_boot` são partições físicas; `vendor_dlkm` é lógica e a gravação via Fastboot usa o modo `fastbootd`. Confirme também se o estado do Android Verified Boot do aparelho aceita as imagens modificadas. O pacote contém somente as três imagens do kernel. [Fastboot no Android](https://source.android.com/docs/core/architecture/bootloader/fastbootd) · [Instruções da Evolution X para o Mi 11](https://evolution-x.org/device/venus)
- Depois do primeiro boot, confirme Wi-Fi, armazenamento, ADB e `adb shell uname -r` com `5.4.302-qgki-g73e93336f3ae`. Esse identificador também existe no kernel original. Para distinguir o kernel desta release, confira `adb shell getprop ro.boot.venus_control`, que deve retornar `docker_r563880c`, e valide o [Docker](../README.md#3-iniciar-o-docker-no-android).

## Conteúdo da release

| Artefato | Conteúdo |
|---|---|
| `venus-20260914-docker.tar.gz` | Kernel ARM64 `Image`, 11 módulos compilados para o ramdisk, a imagem `vendor_dlkm.img` com 96 módulos e os modelos de montagem de `boot` e `vendor_boot`. |
| `venus-20260914-kernel-source.tar.gz` | Fonte correspondente do kernel na revisão `73e93336f3aeb9edd58778af3a398419b9f0b52f`, com os arquivos de licença originais. |
| `SHA256SUMS` | SHA-256 dos dois arquivos da release. |

A montagem usa o ramdisk e o DTB da cópia local da ROM. O pacote é distribuído sem a ROM completa e o boot com Magisk é preparado pelo usuário. Para reproduzir a compilação, consulte a [configuração final](../kernel/venus-20260914-docker.config) e a [receita da compilação](reproducao.md#compilar-a-revisão-usada-na-release).
