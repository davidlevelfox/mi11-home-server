# Reprodução e diagnóstico

Este guia começa com a **Evolution X 12.2**, build de **14/09/2026**, já instalada no **Mi 11 M2011K2G (`venus`)** e com root disponível. Consulte a [preparação opcional da ROM e do Magisk](rom.md) se precisar chegar a essa base. Confirme cada etapa antes de passar à próxima para separar falhas no kernel, no Docker e na rede.

## 1. Identificar a build e preparar o kernel

Registre a saída destes comandos no computador com o ADB autorizado.

```sh
adb shell getprop ro.product.device
adb shell getprop ro.evolution.build.version
adb shell getprop ro.build.ab_update
adb shell getprop ro.boot.slot_suffix
adb shell uname -r
adb shell su -c id
```

Guarde a ROM, as imagens originais da mesma build e um backup dos dados. O aparelho de referência usa slots A/B. Confirme o slot e a compatibilidade das imagens com o guia da sua ROM antes de autorizar qualquer gravação. [Evolution X para o Mi 11](https://evolution-x.org/device/venus)

### Como o kernel de referência foi preparado

1. Parti das [fontes do kernel na revisão usada](https://github.com/Evolution-X-Devices/kernel_xiaomi_venus/tree/73e93336f3aeb9edd58778af3a398419b9f0b52f) e da configuração original extraída da build que estava no aparelho.
2. Usei o Clang Android **r563880c** e mesclei o [fragmento Docker](../kernel/venus-docker.config) antes de compilar `Image` e os módulos. O `kernelrelease` esperado nessa build é `5.4.302-qgki-g73e93336f3ae`.
3. Usei as imagens originais para identificar o layout. No `boot`, substituí o kernel. No `vendor_boot`, mantive o DTB e reempacotei o ramdisk com os módulos recompilados. Também reconstruí o `vendor_dlkm`, com os módulos, dependências e metadados correspondentes.
4. Comparei `vermagic`, dependências, aliases e símbolos dos módulos com os da build original. Conferi o layout das imagens e o tamanho das partições antes de testar o boot. O Magisk foi aplicado à imagem de boot correspondente. [Ferramentas de boot do Android](https://android.googlesource.com/platform/system/tools/mkbootimg/) · [Instalação do Magisk](https://topjohnwu.github.io/Magisk/install.html)

Para comparar o seu resultado com a compilação de referência, use a [configuração original da ROM](../kernel/venus-20260914-original.config) e a [configuração final com suporte ao Docker](../kernel/venus-20260914-docker.config). O [extrator de imagens](rom.md#extrair-as-imagens-da-build-de-referência) prepara as imagens originais a partir do ZIP correspondente.

Para a build exata de 14/09/2026, o [pacote pré-compilado](kernel-precompilado.md) monta as imagens no computador a partir do ZIP original da ROM. Para outras builds, valide a configuração, os módulos e o empacotamento correspondentes no próprio aparelho antes de preparar o Docker.

### Compilar a revisão usada na release

No Linux, extraia o arquivo de fontes da release. Coloque o Clang Android `r563880c` (build `14054515`) e a ferramenta cruzada `aarch64-linux-gnu-` no `PATH`. Prepare também Clang 21 e o linker para compilar as ferramentas do host. Execute na raiz das fontes do kernel, com o caminho da configuração final do projeto.

```bash
mkdir -p out
cp /caminho/mi11-home-server/kernel/venus-20260914-docker.config out/.config
printf '%s\n' '-g73e93336f3ae' > .scmversion

args=(
  ARCH=arm64 O=out LLVM=1 LLVM_IAS=1 CROSS_COMPILE=aarch64-linux-gnu-
  TARGET_PRODUCT=venus HOSTCC=/usr/bin/clang-21 HOSTCXX=/usr/bin/clang++-21
  HOSTLD=/usr/bin/ld KBUILD_BUILD_USER=build-user KBUILD_BUILD_HOST=build-host
  KBUILD_BUILD_VERSION=1 "KBUILD_BUILD_TIMESTAMP=Mon Sep 14 13:46:54 UTC 2026"
)
make "${args[@]}" olddefconfig
make "${args[@]}" -j"$(nproc)" Image modules
make "${args[@]}" INSTALL_MOD_PATH="$PWD/out/modules" INSTALL_MOD_STRIP=1 modules_install
make -s "${args[@]}" kernelrelease
```

O resultado inclui `out/arch/arm64/boot/Image` e os módulos em `out/modules/lib/modules/5.4.302-qgki-g73e93336f3ae`. Use as fontes, a configuração e os módulos da mesma revisão. A montagem das imagens com o pacote da release foi conferida byte a byte. Recompilar a partir das fontes é um procedimento separado, e o hash pode variar com o ambiente de compilação.

### Critério para avançar

O Android inicia com Wi-Fi, armazenamento e ADB operacionais. A configuração final do kernel passa nas verificações necessárias de namespaces, cgroups, bridge e iptables. No teste de referência, usei a revisão do verificador abaixo. [check-config.sh do Moby](https://github.com/moby/moby/blob/01573380f945924cd2b4d99330fb233bc5117bb8/contrib/check-config.sh)

## 2. Montar o ambiente Alpine e Docker

No shell administrativo do Android, use esta estrutura para colocar os arquivos da [tabela do inicializador](../README.md#3-iniciar-o-docker-no-android).

```text
/data/adb/mi11-docker/engine-29-probe/
├── alpine-root/
├── alpine-state/
│   └── daemon.json
├── docker/
├── engine-launch.sh
├── mi11-mount-helper
└── mi11-pivot-root
```

1. Extraia um minirootfs do Alpine ARM64 em `alpine-root/` e instale `iptables`, `iproute2` e `ca-certificates` no rootfs. A referência que conferi no aparelho usa Alpine **3.22.8**.
2. Coloque os binários estáticos ARM64 do Docker em `docker/`. Na referência, o Engine é **29.10.0** e o `fuse-overlayfs` é **1.18**. Confirme que a biblioteca FUSE necessária está disponível dentro do Alpine caso o seu binário seja dinâmico.
3. Configure os links `docker/iptables` e `docker/ip6tables` para os binários legacy dentro do Alpine. Confirme a existência dos destinos dentro de `alpine-root`.
4. Copie [daemon.json](../docker/daemon.json) para `alpine-state/`. Compile os dois auxiliares com os [comandos do README](../README.md#3-iniciar-o-docker-no-android). Copie os auxiliares e o [inicializador](../docker/engine-launch.sh) para o nível mostrado acima.
5. Execute o inicializador em primeiro plano pelo ADB. Em outro shell, confirme `docker info`, a execução de um contêiner e a saída HTTPS. [Alpine ARM64](https://dl-cdn.alpinelinux.org/alpine/v3.22/releases/aarch64/) · [Docker Engine](https://docs.docker.com/engine/install/binaries/) · [FUSE OverlayFS](https://github.com/containers/fuse-overlayfs)

Na instalação testada, o socket fica em `alpine-state/docker.sock` no Android. O daemon vê a mesma pasta como `/srv/docker` dentro do Alpine. Assim, os caminhos de montagem do Compose são interpretados pelo daemon no Alpine, e a pasta de mídia permanece em `alpine-state/media` no Android.

### Diagnóstico por sintoma

| Sintoma | O que conferir |
|---|---|
| Android fica no logo ou perde Wi-Fi | Correspondência entre a ROM, o kernel e os módulos do ramdisk e de `vendor_dlkm`. Faça a recuperação com os arquivos da build que você guardou. |
| Docker não inicia | Log do daemon em primeiro plano, configuração final do kernel, caminhos do rootfs e execução de `fuse-overlayfs --version` dentro do ambiente Linux. |
| Docker inicia e o contêiner fica sem internet | Interface e tabela usadas pelo Wi-Fi, sub-rede da bridge, regras IPv4 de ida e retorno e resolução DNS. |
| O Compose inicia e um painel não abre | Estado e logs do contêiner e teste HTTP no loopback do Mi 11 antes de testar por túnel. |
| Radarr ou Sonarr baixa e o Jellyfin não mostra a mídia | Caminho de download no qBittorrent, estado de importação e acesso do Jellyfin à pasta de destino. |
| A mídia falha no navegador e toca em outro cliente | Codecs reais com `ffprobe` e mapeamento de streams no log do FFmpeg, especialmente se o vídeo está em `copy`. |

Com o cliente configurado para o socket do Mi 11, estes comandos ajudam a localizar a falha de saída da bridge antes de editar rotas.

```sh
docker info --format 'armazenamento={{.Driver}} cgroups={{.CgroupVersion}} arquitetura={{.Architecture}}'
docker network inspect bridge --format '{{range .IPAM.Config}}{{.Subnet}} {{.Gateway}}{{end}}'
ip -4 rule show
ip -4 route show table wlan0
docker run --rm alpine:3.22 wget -qO /dev/null https://example.org/
```

O caso de referência exigiu encaminhar o tráfego da bridge pela tabela do Wi-Fi e manter o retorno pela tabela principal do Android. Aplique qualquer mudança só depois de confirmar os nomes de tabela e interface e o intervalo da bridge no seu aparelho. Valide internet, DNS e SSH antes de configurar reinício automático.

## 3. Validar o servidor

1. Com Docker e Compose funcionando, suba os serviços conforme o [README](../README.md#4-subir-a-central-de-mídia).
2. Teste o Jellyfin pelo túnel antes de configurar os outros painéis. O teste de saúde pode ser feito com `curl -fsS http://127.0.0.1:8096/health` no computador que abriu o túnel.
3. Use um arquivo de teste que você possa distribuir para verificar importação e reprodução. Confirme o codec e a legenda antes de avaliar o desempenho.
4. Após validar manualmente, configure o boot do Docker com os scripts de inicialização do Magisk. Reinicie só quando tiver acesso USB e recuperação disponíveis. Confirme a versão do daemon, os contêineres e o acesso pelo Tailscale depois do boot.

Se uma etapa divergir, envie um [relato de teste](../CONTRIBUTING.md) com a versão usada e a primeira falha observada.
