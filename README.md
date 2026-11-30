# Docker no Xiaomi Mi 11

Guia para configurar um Xiaomi Mi 11 como servidor de contêineres. O Docker Engine roda em um ambiente Alpine ARM64 sobre o kernel do Android. O procedimento termina ao validar o daemon, a execução de contêineres e o acesso à rede. Cada aplicação pode ser implantada depois conforme o uso do servidor.

> [!WARNING]
> Alterar a ROM, o kernel ou as imagens de boot pode apagar dados ou impedir que o aparelho inicie (brick). Quem decide seguir o guia assume os riscos. Os responsáveis pelo projeto não se responsabilizam por danos, perda de dados ou aparelhos inutilizados.

[Etapas da instalação](#etapas-da-instalação) · [Kernel pré-compilado](docs/kernel-precompilado.md) · [Reprodução e diagnóstico](docs/reproducao.md) · [Como contribuir](CONTRIBUTING.md)

## Compatibilidade

| Componente | Configuração de referência |
|---|---|
| Aparelho | Xiaomi Mi 11 global, M2011K2G, codinome `venus`, ARM64 |
| ROM | Evolution X 12.2, Android 17, build de 14/09/2026 |
| Kernel | Linux `5.4.302-qgki-g73e93336f3ae`, com suporte a namespaces, cgroups e bridge |
| Acesso administrativo | Root no Android e ADB autorizado |
| Docker | Engine 29.10.0, Alpine 3.22.8, cgroups v2, iptables legacy e `fuse-overlayfs` |

A configuração de referência foi validada em um aparelho. Use o identificador completo da build para conferir a compatibilidade do kernel e dos módulos. A mesma versão da Evolution X pode ter várias builds. Consulte o guia da ROM para obter o nome e o SHA-256 do ZIP exato. O endereço original retornou HTTP 404 na consulta de 30/11/2026. [Build de referência](docs/rom.md#identificar-a-build-de-referência)

## Etapas da instalação

1. [Confirmar a build e o root](#1-confirmar-a-build-e-o-root)
2. [Preparar o kernel para os contêineres](#2-preparar-o-kernel-para-os-contêineres)
3. [Iniciar o Docker no Android](#3-iniciar-o-docker-no-android)
4. [Validar o Docker](#4-validar-o-docker)

## 1. Confirmar a build e o root

No computador, com o ADB autorizado por USB, confira a ROM, o kernel e o acesso administrativo.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.build.version.release
adb shell getprop ro.evolution.build.version
adb shell getprop ro.vendor_dlkm.build.version.incremental
adb shell uname -r
adb shell su -c id
```

Confira o codinome `venus`, o identificador `EvolutionX-17.0-20260914-venus-12.2-Official` e o resultado `uid=0`. Se `ro.evolution.build.version` estiver vazio, confirme o identificador e o SHA-256 do ZIP usado na instalação e confira o valor `1789381682` na propriedade da partição `vendor_dlkm`. Se a ROM ou o root ainda precisarem ser preparados, consulte o guia correspondente. [Preparação da ROM e do Magisk](docs/rom.md)

## 2. Preparar o kernel para os contêineres

Se o kernel já tem suporte ao Docker, avance para a etapa 3. Para a build exata de 14/09/2026, o pacote pré-compilado usa o ZIP da ROM para montar `boot.img`, `vendor_boot.img` e `vendor_dlkm.img`. Para compilar o kernel, consulte a configuração e o procedimento de empacotamento da revisão de referência. [Kernel pré-compilado](docs/kernel-precompilado.md) · [Compilação e diagnóstico do kernel](docs/reproducao.md#1-identificar-a-build-e-preparar-o-kernel)

Antes de modificar o kernel, guarde o ZIP da ROM instalada, as imagens originais da mesma build e um backup dos dados. Com o novo kernel em execução, confira o Wi-Fi, o armazenamento e o ADB antes de instalar o Docker.

## 3. Iniciar o Docker no Android

Use o diretório `/data/adb/mi11-docker/engine-29-probe` no armazenamento interno do Android. Mantenha o diretório e o socket do Docker acessíveis somente ao administrador.

| Caminho relativo ao diretório de instalação | Conteúdo |
|---|---|
| `alpine-root/` | Alpine minirootfs ARM64 descompactado |
| `docker/` | Binários estáticos ARM64 do Docker e executável `fuse-overlayfs` compatível com o Alpine |
| `alpine-state/daemon.json` | [Configuração do daemon](docker/daemon.json) |
| `mi11-mount-helper`, `mi11-pivot-root` | Auxiliares ARM64 compilados com o Android NDK |
| `engine-launch.sh` | [Inicializador do Docker](docker/engine-launch.sh) |

Baixe e confira os arquivos de instalação. Extraia o minirootfs em `alpine-root/` e os binários do Docker diretamente em `docker/`. Coloque `fuse-overlayfs` junto aos binários do Docker. Se o executável for dinâmico, disponibilize as dependências no Alpine. [Alpine ARM64](https://dl-cdn.alpinelinux.org/alpine/v3.22/releases/aarch64/) · [Binários Docker](https://docs.docker.com/engine/install/binaries/) · [FUSE OverlayFS](https://github.com/containers/fuse-overlayfs)

No computador, adicione a pasta `bin` da toolchain do Android NDK ao `PATH`. Na raiz deste repositório, compile os auxiliares e copie os dois executáveis para o diretório de instalação no Android. [Android NDK](https://developer.android.com/ndk/downloads)

```sh
aarch64-linux-android35-clang -O2 docker/mount-helper.c -o mi11-mount-helper
aarch64-linux-android35-clang -O2 docker/pivot-root.c -o mi11-pivot-root
```

No shell root do Android, instale os pacotes de rede no Alpine e configure os atalhos para iptables legacy em uma instalação nova.

```sh
engine=/data/adb/mi11-docker/engine-29-probe
/system/bin/chroot "$engine/alpine-root" /sbin/apk add --no-cache \
  iptables-legacy iproute2 ca-certificates
ln -s /usr/sbin/iptables-legacy "$engine/docker/iptables"
ln -s /usr/sbin/ip6tables-legacy "$engine/docker/ip6tables"
chmod 0700 "$engine/mi11-mount-helper" "$engine/mi11-pivot-root" "$engine/docker/fuse-overlayfs"
```

No computador, inicie o daemon por ADB e mantenha a sessão aberta durante a validação.

```sh
adb shell su -c '/system/bin/sh /data/adb/mi11-docker/engine-29-probe/engine-launch.sh'
```

## 4. Validar o Docker

Em outro shell root do Android, use o socket local para verificar o daemon e executar um contêiner temporário.

```sh
engine=/data/adb/mi11-docker/engine-29-probe
export DOCKER_HOST="unix://$engine/alpine-state/docker.sock"
"$engine/docker/docker" info
"$engine/docker/docker" run --rm alpine:3.22 uname -m
"$engine/docker/docker" run --rm alpine:3.22 wget -qO /dev/null https://example.org/
```

O primeiro comando deve mostrar os dados do servidor, incluindo o driver `fuse-overlayfs` e cgroups v2. O segundo deve retornar `aarch64`. O terceiro deve terminar com sucesso e confirma a saída HTTPS a partir da bridge do Docker. Se um teste falhar, verifique a etapa correspondente. [Guia de diagnóstico](docs/reproducao.md#diagnóstico-por-sintoma)

Com esses testes concluídos, o Mi 11 pode executar imagens compatíveis com `linux/arm64`. Para relatar uma falha ou compartilhar a validação de outra build, consulte o [guia de contribuição](CONTRIBUTING.md).
